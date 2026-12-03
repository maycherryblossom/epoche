"""사이트 논문 카드의 썸네일(첫 그림)을 내 컴퓨터에 만든다.

  python3 epoche/epoche.py thumbs              # site/data/*.json 중 썸네일 없는 arXiv 논문
  python3 epoche/epoche.py thumbs --limit 20

그림 파일은 site/img/<arxiv>.jpg에 저장하고(.gitignore로 저장소에 안 올라간다),
데이터 항목에 img, f, w, h를 채운다. 그림 출처는 논문의 Figure 1이다
(PyMuPDF가 있으면 PDF에서 잘라 내고, 없으면 arXiv HTML의 첫 그림).
"""
import json, re, shutil, subprocess, tempfile, time
from pathlib import Path

ARXIV = re.compile(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})")
WIDTH = 640


def _dump(items):
    return "[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in items) + "\n]\n"


def add_thumbs(data_path, imgdir, maker, limit=None, log=lambda *_: None):
    """썸네일 없는 arXiv 항목마다 maker(aid, out_path) -> (w, h) 또는 None. 채운 수."""
    p = Path(data_path)
    items = json.loads(p.read_text(encoding="utf-8"))
    imgdir = Path(imgdir)
    imgdir.mkdir(parents=True, exist_ok=True)
    n = tried = 0
    for x in items:
        if x.get("img") and x.get("f"):
            continue
        m = ARXIV.search(x.get("url", ""))
        if not m:
            continue
        if limit is not None and tried >= limit:
            break
        tried += 1
        aid = m.group(1)
        try:
            size = maker(aid, imgdir / f"{aid}.jpg")
        except Exception as e:
            log(f"  {aid}: 실패 {e}")
            size = None
        if not size:
            log(f"  {aid}: 그림 없음")
            continue
        x["img"], x["f"], x["w"], x["h"] = True, aid, int(size[0]), int(size[1])
        n += 1
        log(f"  {aid}: {size[0]}x{size[1]}")
    if n:
        p.write_text(_dump(items), encoding="utf-8")
    return n


def _to_jpg(data, out):
    """그림 바이트 → 가로 640px jpg. (w, h)"""
    try:
        from PIL import Image
        import io
        im = Image.open(io.BytesIO(data))
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            bg = Image.new("RGB", im.size, "white")
            bg.paste(im, mask=im.split()[-1])
            im = bg
        else:
            im = im.convert("RGB")
        if im.width > WIDTH:
            im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
        im.save(out, quality=82)
        return im.size
    except ImportError:
        pass
    try:
        import pymupdf
        pix = pymupdf.Pixmap(data)
        if pix.alpha:
            pix = pymupdf.Pixmap(pix, 0)
        if pix.width > WIDTH:
            pix = pymupdf.Pixmap(pix, WIDTH, round(pix.height * WIDTH / pix.width), None)
        pix.save(str(out), jpg_quality=82)
        return pix.width, pix.height
    except ImportError:
        pass
    if shutil.which("sips"):
        with tempfile.NamedTemporaryFile(suffix=".img") as t:
            t.write(data)
            t.flush()
            r = subprocess.run(["sips", "-s", "format", "jpeg", "-Z", str(WIDTH), t.name, "--out", str(out)], capture_output=True)
            if r.returncode == 0:
                o = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(out)], capture_output=True, text=True).stdout
                w, h = re.findall(r"pixel(?:Width|Height): (\d+)", o)
                return int(w), int(h)
    return None  # 변환 도구가 없으면 만들지 않는다


def html_img_url(aid, page, src):
    """arXiv HTML의 그림 src → 절대 URL. <base>가 없으면 페이지 주소(/html/<id>) 기준으로 푼다.
    풀린 주소가 https://arxiv.org가 아니면 None (file://, 로컬 주소 등을 받지 않는다)."""
    from urllib.parse import urljoin, urlparse
    base = re.search(r'<base href="([^"]+)"', page)
    url = urljoin(base.group(1) if base else f"https://arxiv.org/html/{aid}", src)
    u = urlparse(url)
    if u.scheme != "https" or u.hostname not in ("arxiv.org", "www.arxiv.org"):
        return None
    return url


def make_thumb(aid, out, get, source):
    """논문 Figure 1을 out(jpg)으로. get = epoche.get, source = epoche/source.py 모듈."""
    data = None
    if source.has_pymupdf():
        with tempfile.TemporaryDirectory() as td:
            pdf = Path(td, "p.pdf")
            pdf.write_bytes(get(f"https://arxiv.org/pdf/{aid}", binary=True))
            figs = source.pdf_figures(pdf, td, zoom=2)
            if figs:
                data = Path(td, figs[0]["file"]).read_bytes()
    if data is None:
        try:
            page = get(f"https://arxiv.org/html/{aid}")
        except Exception:
            page = ""
        if "ltx_document" in page:
            _, figs = source.html_to_markdown(page)
            for f in figs:
                url = f["img"] and html_img_url(aid, page, f["img"])
                if url:
                    data = get(url, binary=True)
                    break
    time.sleep(1)
    return _to_jpg(data, out) if data else None
