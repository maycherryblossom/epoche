"""논문 원문을 로컬 파일로 받아 둔다. 에이전트가 웹 대신 이 파일을 읽고 쓴다.

  python3 epoche/epoche.py fetch 2612.01152            # sources/2612.01152/ 에 저장
  python3 epoche/epoche.py fetch 2612.01152 --out DIR

만드는 파일
  text.md      본문 (arXiv HTML → Markdown, 없으면 PDF 글자). 수식은 $TeX$, 그림·표 캡션은 [Figure N] 줄
  figures.md   그림 목록: 번호, 쪽, 파일, 원문 캡션
  fig-NN.png   그림 (PyMuPDF가 있으면 PDF에서 잘라 내고, 없으면 HTML에 들어 있는 그림만)
  paper.pdf    원문 PDF (PyMuPDF가 있을 때만 받는다)
  status.json  본문 출처(html|pdf|none)와 그림 수. 에이전트는 이것부터 본다

PyMuPDF는 선택이다: python3 -m pip install pymupdf
이 폴더는 내 컴퓨터에만 둔다(.gitignore). 원문·그림은 저장소에 올리지 않는다.
"""
import html, json, re
from html.parser import HTMLParser
from pathlib import Path

TABLE_RE = re.compile(r"^\s*Table\s*(\d+)(?:\s*[:.|]|\s+(?=[A-Z(]))")
CAPTION_RE = re.compile(r"^\s*(?:Figure|Fig\.)\s*(\d+)(?:\s*[:.|]|\s+(?=[A-Z(]))")


# ---------- arXiv HTML (LaTeXML) → Markdown ----------
class _LtxParser(HTMLParser):
    BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "figcaption", "tr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.figs = [], []
        self.buf = []
        self.skip = 0          # bibliography, nav, math 내부 등 버리는 깊이
        self.stack = []        # (tag, skipping)
        self.fig = None        # 지금 읽는 figure
        self.cells, self.in_cell = None, False
        self.list_depth = 0
        self.head = None
        self.in_article = False

    def _flush(self, prefix=""):
        t = re.sub(r"\s+", " ", "".join(self.buf)).strip()
        self.buf = []
        if t and self.in_article:
            self.out.append(prefix + t)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class") or ""
        toks = set(cls.split())
        if tag == "article":
            self.in_article = True
        skipping = False
        if tag in ("nav", "header", "footer", "script", "style", "button", "form") \
                or toks & {"ltx_bibliography", "ltx_page_footer", "ltx_authors", "ltx_dates", "ltx_role_footnote", "ltx_tag_item"}:
            skipping = True
        if tag == "math":
            if not self.skip:
                self.buf.append(f" ${a.get('alttext', '').strip()}$ ")
            skipping = True
        if tag == "annotation" or tag == "annotation-xml":
            skipping = True
        self.stack.append((tag, skipping))
        if skipping:
            self.skip += 1
            return
        if self.skip:
            return
        if tag == "figure":
            kind = "table" if "ltx_table" in cls else "figure"
            self.fig = {"kind": kind, "n": None, "caption": "", "img": None, "imgs": []}
        elif tag == "img" and self.fig is not None:
            src = a.get("src") or ""
            if src and "ltx_missing" not in cls:
                self.fig["imgs"].append(src)
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._flush()
            self.head = tag
        elif tag == "tr":
            self._flush()
            self.cells = []
        elif tag in ("td", "th") and self.cells is not None:
            self.in_cell = True
            self.buf = []
        elif tag in ("ul", "ol"):
            self.list_depth += 1
        elif tag in ("p", "li", "figcaption", "div") and not self.in_cell:
            self._flush(self._prefix())
        elif tag == "br":
            self.buf.append(" ")

    def _prefix(self):
        return "- " if self.list_depth else ""

    def handle_endtag(self, tag):
        while self.stack:
            t, skipping = self.stack.pop()
            if skipping:
                self.skip -= 1
            if t == tag:
                break
        if self.skip:
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            level = {"h1": "#", "h2": "##", "h3": "###"}.get(tag, "####")
            self._flush(level + " ")
            self.head = None
        elif tag in ("td", "th") and self.cells is not None:
            self.cells.append(re.sub(r"\s+", " ", "".join(self.buf)).strip())
            self.buf, self.in_cell = [], False
        elif tag == "tr" and self.cells is not None:
            if any(self.cells):
                self.out.append("| " + " | ".join(self.cells) + " |")
            self.cells = None
        elif tag == "figcaption" and self.fig is not None:
            t = re.sub(r"\s+", " ", "".join(self.buf)).strip()
            self.buf = []
            m = re.match(r"(Figure|Table|Fig\.)\s*(\d+)\s*[:.]?\s*(.*)", t, re.S)
            if m:
                self.fig["n"] = int(m.group(2))
                self.fig["caption"] = m.group(3).strip()
                label = "Table" if self.fig["kind"] == "table" else "Figure"
                self.out.append(f"[{label} {self.fig['n']}] {self.fig['caption']}")
            elif t:
                self.out.append(t)
        elif tag == "figure" and self.fig is not None:
            f = self.fig
            self.fig = None
            if f["kind"] == "figure" and f["n"] is not None and not any(x["n"] == f["n"] for x in self.figs):
                f["img"] = f["imgs"][0] if f["imgs"] else None
                self.figs.append(f)
        elif tag in ("ul", "ol"):
            self.list_depth = max(0, self.list_depth - 1)
        elif tag in ("p", "li", "div") and not self.in_cell:
            self._flush(self._prefix())

    def handle_data(self, data):
        if not self.skip and self.in_article:
            self.buf.append(data)


def html_to_markdown(page):
    """LaTeXML 페이지 → (markdown, 그림 목록[{n, caption, img(없으면 None), imgs}])."""
    p = _LtxParser()
    p.feed(page)
    p._flush()
    lines, prev = [], None
    for line in p.out:
        line = re.sub(r" +([.,;:)])", r"\1", re.sub(r"\s+", " ", line)).strip()
        if not line or line == prev:
            continue
        if lines:
            same = (line[0] == "|" and prev[0] == "|") or (line[:2] == "- " and prev[:2] == "- ")
            lines.append("\n" if same else "\n\n")
        lines.append(line)
        prev = line
    md = "".join(lines).strip() + "\n"
    return md, [{k: f[k] for k in ("n", "caption", "img", "imgs")} for f in sorted(p.figs, key=lambda f: f["n"])]


# ---------- PDF 그림 영역 ----------
def _overlap(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))


def figure_region(cap, graphics, paras, page):
    """캡션 바로 위의 그림 영역 (x0, y0, x1, y1). 없으면 None.

    cap: 캡션 글 상자, graphics: 그림·벡터 도형 상자들, paras: 경계 상자들(본문 문단, 다른 캡션, 표), page: 쪽 상자.
    캡션과 같은 단(column) 안에서, 캡션 위로 가장 가까운 본문 문단 아래까지의 도형을 합친다.
    """
    px0, _, px1, _ = page
    W = px1 - px0
    full = (cap[2] - cap[0]) > 0.55 * W
    if full:
        c0, c1 = cap[0], cap[2]
    else:
        mid = px0 + W / 2
        c0, c1 = (px0, mid) if (cap[0] + cap[2]) / 2 < mid else (mid, px1)

    def in_col(r):
        w = max(r[2] - r[0], 1e-6)
        return _overlap(r[0], r[2], c0, c1) / w > 0.5

    def touches_col(r):
        return _overlap(r[0], r[2], c0, c1) > 0.3 * (c1 - c0)

    top = max([p[3] for p in paras if touches_col(p) and p[3] <= cap[1] + 2] or [page[1]])
    chosen = [(g[0], max(g[1], top), g[2], g[3]) for g in graphics
              if in_col(g) and g[3] <= cap[1] + 5 and g[3] > top + 10]
    if chosen:
        return (min(g[0] for g in chosen), min(g[1] for g in chosen),
                max(g[2] for g in chosen), max(g[3] for g in chosen))
    if cap[1] - top > 40:
        return (cap[0] if full else c0, top, cap[2] if full else c1, cap[1])
    return None


def table_graphics(table_caps, graphics):
    """표 캡션 바로 아래(30pt 안)에서 시작하는 도형 = 표. 그림 영역의 경계로 쓴다."""
    out = []
    for g in graphics:
        for t in table_caps:
            if 0 <= g[1] - t[3] < 30 and _overlap(g[0], g[2], t[0], t[2]) > 0:
                out.append(g)
                break
    return out


def table_rows(table_caps, texts, gap=15.5):
    """표 캡션 바로 아래로 줄줄이(간격 gap 안) 이어지는 글 상자 = 표 내용."""
    out = []
    for t in table_caps:
        bottom = t[3]
        for b in sorted((b for b in texts if b[1] >= t[3] - 1 and _overlap(b[0], b[2], t[0], t[2]) > 0), key=lambda b: b[1]):
            if b[1] - bottom > gap:
                break
            out.append(b)
            bottom = max(bottom, b[3])
    return out


def _inside(r, outer, pad=2):
    return r[0] >= outer[0] - pad and r[1] >= outer[1] - pad and r[2] <= outer[2] + pad and r[3] <= outer[3] + pad


def pdf_figures(pdf_path, outdir, zoom=3):
    """PDF에서 그림을 잘라 fig-NN.png로 저장. [{n, page, file, caption}]"""
    import pymupdf
    doc = pymupdf.open(pdf_path)
    found = {}
    for pno, page in enumerate(doc, start=1):
        rect = tuple(page.rect)
        blocks = [b for b in page.get_text("dict")["blocks"] if b.get("type") == 0]
        texts = []
        for b in blocks:
            t = " ".join(s["text"] for l in b["lines"] for s in l["spans"]).strip()
            texts.append((tuple(b["bbox"]), t, len(b["lines"])))
        graphics = [tuple(r) for r in page.cluster_drawings()] if hasattr(page, "cluster_drawings") else []
        graphics += [tuple(i["bbox"]) for i in page.get_image_info()]
        graphics = [g for g in graphics if (g[2] - g[0]) > 15 and (g[3] - g[1]) > 15]
        caps = [(bb, t) for bb, t, _ in texts if CAPTION_RE.match(t)]
        tcaps = [bb for bb, t, _ in texts if TABLE_RE.match(t)]
        tables = table_graphics(tcaps, graphics)
        graphics = [g for g in graphics if g not in tables]
        cap_boxes = {bb for bb, _ in caps}
        paras = [bb for bb, t, nl in texts
                 if bb not in cap_boxes and nl >= 2 and len(t) > 120
                 and not any(_inside(bb, g) for g in graphics)]
        paras += tcaps + tables + table_rows(tcaps, [bb for bb, _, _ in texts if bb not in tcaps])
        for bb, t in caps:
            bounds = paras + [c for c, _ in caps if c != bb]
            n = int(CAPTION_RE.match(t).group(1))
            if n in found:
                continue
            reg = figure_region(bb, graphics, bounds, rect)
            if not reg or (reg[3] - reg[1]) < 30:
                continue
            clip = pymupdf.Rect(reg) & page.rect
            pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip)
            name = f"fig-{n:02d}.png"
            pix.save(str(Path(outdir) / name))
            found[n] = {"n": n, "page": pno, "file": name,
                        "caption": re.sub(r"\s+", " ", CAPTION_RE.sub("", t, count=1)).strip()}
    return [found[k] for k in sorted(found)]


def render(pdf_path, page_no, out, box=None, zoom=3):
    """쪽 전체 또는 일부(box = x0 y0 x1 y1, 쪽 크기에 대한 0~1 비율)를 그림 파일로. 자동으로 잘린 그림을 고칠 때 쓴다."""
    import pymupdf
    page = pymupdf.open(pdf_path)[page_no - 1]
    clip = None
    if box:
        r = page.rect
        clip = pymupdf.Rect(r.x0 + box[0] * r.width, r.y0 + box[1] * r.height,
                            r.x0 + box[2] * r.width, r.y0 + box[3] * r.height)
    page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip).save(str(out))
    return out


def pdf_text(pdf_path):
    import pymupdf
    doc = pymupdf.open(pdf_path)
    return "\n\n".join(f"## p. {i}\n\n{p.get_text().strip()}" for i, p in enumerate(doc, start=1)) + "\n"


def has_pymupdf():
    try:
        import pymupdf  # noqa: F401
        return True
    except ImportError:
        return False


# ---------- 받기 ----------
def fetch(aid, ver, outdir, get, log=print):
    """원문을 outdir에 받는다. get(url, binary=False)는 epoche.get. status dict를 돌려준다."""
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    status = {"arxiv": aid, "version": ver, "text": "none", "figures": 0, "figures_in_paper": None,
              "pymupdf": has_pymupdf(), "notes": []}
    md, html_figs = None, []
    try:
        page = get(f"https://arxiv.org/html/{aid}{ver}")
        if "ltx_document" in page:
            md, html_figs = html_to_markdown(page)
            status["text"] = "html"
    except Exception as e:
        status["notes"].append(f"HTML 없음: {e}")

    figs = []
    if status["pymupdf"]:
        pdf = out / "paper.pdf"
        try:
            pdf.write_bytes(get(f"https://arxiv.org/pdf/{aid}{ver}", binary=True))
            figs = pdf_figures(pdf, out)
            if md is None:
                md = pdf_text(pdf)
                status["text"] = "pdf"
        except Exception as e:
            status["notes"].append(f"PDF 처리 실패: {e}")
    if not figs and html_figs:
        base = f"https://arxiv.org/html/{aid}{ver}/"
        for f in html_figs:
            if not f["img"]:
                continue
            url = f["img"] if f["img"].startswith("http") else base + f["img"].lstrip("./")
            try:
                data = get(url, binary=True)
            except Exception:
                continue
            ext = ".png" if data[:4] == b"\x89PNG" else ".jpg" if data[:3] == b"\xff\xd8\xff" else None
            if not ext:
                continue
            name = f"fig-{f['n']:02d}{ext}"
            (out / name).write_bytes(data)
            figs.append({"n": f["n"], "page": None, "file": name, "caption": f["caption"]})
        if any(not f["img"] for f in html_figs):
            status["notes"].append("HTML에 빠진 그림이 있다. PyMuPDF를 설치하면 PDF에서 잘라 온다")

    caps = {f["n"]: f["caption"] for f in html_figs}
    for f in figs:
        if caps.get(f["n"]):
            f["caption"] = caps[f["n"]]
    status["figures"] = len(figs)
    status["figures_in_paper"] = max([f["n"] for f in html_figs] + [f["n"] for f in figs], default=0)
    if md is None:
        status["notes"].append("본문을 받지 못했다. 초록만 보고 쓰고 노트에 '본문 미확인'을 단다")
    else:
        head = f"<!-- arXiv {aid}{ver} · 출처: {status['text']} · 이 파일은 읽기용 사본이다. 문장을 노트에 옮기지 않는다 -->\n\n"
        (out / "text.md").write_text(head + md, encoding="utf-8")
    rows = ["| 번호 | 쪽 | 파일 | 원문 캡션 |", "|---|---|---|---|"]
    have = {f["n"] for f in figs}
    for f in figs:
        rows.append(f"| Fig. {f['n']} | {f['page'] or ''} | {f['file']} | {f['caption'][:300]} |")
    for f in html_figs:
        if f["n"] not in have:
            rows.append(f"| Fig. {f['n']} |  | (없음) | {f['caption'][:300]} |")
    (out / "figures.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    (out / "status.json").write_text(json.dumps(status, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"{aid}{ver}: 본문 {status['text']} · 그림 {status['figures']}/{status['figures_in_paper'] or '?'} → {out}")
    for n in status["notes"]:
        log("  - " + n)
    return status
