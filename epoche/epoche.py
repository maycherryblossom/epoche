#!/usr/bin/env python3
"""epochē — 논문·뉴스를 Obsidian 노트로 모으고 확인하는 도구 (표준 라이브러리만 사용).

  python3 epoche/epoche.py add 2611.33764 https://arxiv.org/abs/2612.01242
  python3 epoche/epoche.py verify            # 학회 '저자 표기'만 있는 노트를 다시 확인
  python3 epoche/epoche.py verify --all
  python3 epoche/epoche.py venue "논문 제목"   # 노트 없이 학회만 확인
  python3 epoche/epoche.py fetch 2612.01152    # 본문·그림을 sources/<id>/에 받기 (에이전트가 읽을 사본)
  python3 epoche/epoche.py crop sources/<id>/paper.pdf 4 fig-03.png 0.1 0.2 0.9 0.5   # 그림 다시 자르기
  python3 epoche/epoche.py thumbs               # 사이트 논문 카드에 썸네일 채우기 (site/img/, 로컬만)
  python3 epoche/epoche.py check 노트.md        # 노트가 skill 규칙을 지켰는지 검사

결정적인 일(메타데이터, 라이선스, 학회 확인, 피규어 저장, 노트 만들기)만 한다.
한 줄 훅·요약·테마는 AI 에이전트가 skills/ 규칙대로 노트에 채운다.

필요한 네트워크 호스트: arxiv.org, api2.openreview.net, api.openalex.org
"""
import argparse, datetime as dt, html, json, os, re, shutil, subprocess, sys, time, tomllib, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = "epoche/0.1 (research notes tool)"


# ---------- config ----------
def load_config(path=None):
    p = Path(path) if path else HERE / "epoche.toml"
    if not p.exists():
        p = HERE / "epoche.example.toml"
    cfg = tomllib.loads(p.read_text(encoding="utf-8"))
    base = p.parent
    vault = Path(os.path.expanduser(cfg.get("vault", "vault")))
    cfg["_vault"] = vault if vault.is_absolute() else (base / vault).resolve()
    cfg["_templates"] = (base / cfg.get("templates", "templates")).resolve()
    return cfg


# ---------- http ----------
def get(url, binary=False, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                b = r.read()
                return b if binary else b.decode("utf-8", "replace")
        except Exception as e:  # network errors, 429, 5xx
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))


# ---------- frontmatter (YAML subset: scalars, JSON-style strings and lists) ----------
def fm_value(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, (list, tuple)):
        return json.dumps(list(v), ensure_ascii=False)
    if isinstance(v, (dt.date,)):
        return v.isoformat()
    s = str(v)
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return s
    return json.dumps(s, ensure_ascii=False)


def split_note(text):
    """-> (list of [key, raw_lines], body). Unknown YAML is kept verbatim."""
    if not text.startswith("---\n"):
        return [], text
    end = text.find("\n---", 4)
    if end < 0:
        return [], text
    head, body = text[4:end], text[end + 4:].lstrip("\n")
    items = []
    for line in head.split("\n"):
        m = re.match(r"^([A-Za-z0-9_\-]+):(.*)$", line)
        if m and not line.startswith(" "):
            items.append([m.group(1), [line]])
        elif items:
            items[-1][1].append(line)
    return items, body


def parse_raw(lines):
    first = lines[0].split(":", 1)[1].strip()
    if len(lines) > 1 and not first:
        vals = [l.strip()[2:].strip().strip('"') for l in lines[1:] if l.strip().startswith("- ")]
        return vals
    if first == "":
        return None
    if first in ("true", "false"):
        return first == "true"
    try:
        return json.loads(first)
    except Exception:
        return first.strip("'\"")


def read_props(text):
    items, _ = split_note(text)
    return {k: parse_raw(v) for k, v in items}


def update_props(text, changes):
    items, body = split_note(text)
    keys = [k for k, _ in items]
    for k, v in changes.items():
        line = [f"{k}: {fm_value(v)}"]
        if k in keys:
            items[keys.index(k)][1] = line
        else:
            items.append([k, line])
    head = "\n".join(l for _, ls in items for l in ls)
    return f"---\n{head}\n---\n\n{body}"


def render(template, props, fields):
    head = "\n".join(f"{k}: {fm_value(v)}" for k, v in props.items())
    out = template.replace("{{frontmatter}}", head)
    for k, v in fields.items():
        out = out.replace("{{" + k + "}}", v or "")
    return out


# ---------- arXiv ----------
LICENSES = {
    "creativecommons.org/licenses/by/4.0": "CC BY 4.0",
    "creativecommons.org/licenses/by-sa/4.0": "CC BY-SA 4.0",
    "creativecommons.org/licenses/by-nc-sa/4.0": "CC BY-NC-SA 4.0",
    "creativecommons.org/licenses/by-nc-nd/4.0": "CC BY-NC-ND 4.0",
    "creativecommons.org/publicdomain/zero/1.0": "CC0 1.0",
    "arxiv.org/licenses/nonexclusive-distrib/1.0": "arXiv non-exclusive",
}


def arxiv_id(s):
    m = re.search(r"(\d{4}\.\d{4,5})(v\d+)?", s)
    if not m:
        raise SystemExit(f"arXiv 번호를 찾지 못했어요: {s}")
    return m.group(1)


def arxiv_meta(aid):
    p = get(f"https://arxiv.org/abs/{aid}")
    meta = lambda n: [html.unescape(x).strip() for x in re.findall(rf'<meta name="{n}" content="(.*?)"\s*/?>', p, re.S)]
    title = (meta("citation_title") or [""])[0]
    if not title:
        raise SystemExit(f"arXiv에서 {aid}를 찾지 못했어요.")
    authors = [" ".join(reversed(a.split(", ", 1))) if ", " in a else a for a in meta("citation_author")]
    date = (meta("citation_date") or [""])[0].replace("/", "-")
    online = (meta("citation_online_date") or [date])[0].replace("/", "-")
    ver = re.search(rf"arxiv\.org/abs/{re.escape(aid)}(v\d+)", p)
    cm = re.search(r'<td class="tablecell comments[^"]*">(.*?)</td>', p, re.S)
    lic = re.search(r"(creativecommons\.org/(?:licenses|publicdomain)/[a-z\-]+/[\d.]+|arxiv\.org/licenses/[a-z\-]+/[\d.]+)", p)
    return {
        "arxiv": aid,
        "version": ver.group(1) if ver else "v1",
        "title": re.sub(r"\s+", " ", title),
        "authors": authors,
        "published": date or online,
        "updated": online,
        "abstract": re.sub(r"\s+", " ", (meta("citation_abstract") or [""])[0]),
        "comments": re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", cm.group(1)))).strip() if cm else "",
        "license": LICENSES.get(lic.group(1), lic.group(1)) if lic else "",
    }


SKIP_IMG = re.compile(r"logo|icon|emoji|badge|hugging|orcid|static\.arxiv|\.svg$|^data:", re.I)


def fetch_figure(aid, ver, figdir):
    """arXiv HTML 버전의 첫 그림을 로컬에만 저장한다. 없으면 None."""
    try:
        page = get(f"https://arxiv.org/html/{aid}{ver}")
    except Exception:
        return None
    srcs = [s for s in re.findall(r'<img[^>]*src="([^"]+)"', page) if not SKIP_IMG.search(s)]
    figdir.mkdir(parents=True, exist_ok=True)
    for src in srcs[:4]:
        url = src if src.startswith("http") else "https://arxiv.org/html/" + src.lstrip("./")
        try:
            data = get(url, binary=True)
        except Exception:
            continue
        if not (data[:3] == b"\xff\xd8\xff" or data[:8] == b"\x89PNG\r\n\x1a\n" or data[:4] == b"RIFF"):
            continue
        ext = ".jpg" if data[:3] == b"\xff\xd8\xff" else ".png" if data[:4] == b"\x89PNG" else ".webp"
        out = figdir / f"{aid}{ver}{ext}"
        try:  # Pillow가 있으면 640px로 줄여 webp로 저장
            from PIL import Image
            import io
            im = Image.open(io.BytesIO(data))
            if im.width < 300:
                continue
            if im.mode in ("RGBA", "LA", "P"):
                im = im.convert("RGBA"); bg = Image.new("RGB", im.size, "white"); bg.paste(im, mask=im.split()[-1]); im = bg
            else:
                im = im.convert("RGB")
            if im.width > 640:
                im = im.resize((640, round(im.height * 640 / im.width)), Image.LANCZOS)
            out = figdir / f"{aid}{ver}.webp"
            im.save(out, quality=80, method=6)
        except ImportError:
            out.write_bytes(data)
            if shutil.which("sips"):  # macOS 기본 도구로 640px jpg
                jpg = figdir / f"{aid}{ver}.jpg"
                r = subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "80", "-Z", "640", str(out), "--out", str(jpg)], capture_output=True)
                if r.returncode == 0 and jpg.exists():
                    if out != jpg:
                        out.unlink()
                    out = jpg
        return out
    return None


# ---------- venue check ----------
VENUE_NAMES = [
    (r"User Interface Software and Technology", "UIST"),
    (r"Interactive,? Mobile,? Wearable and Ubiquitous", "IMWUT"),
    (r"Human Factors in Computing Systems", "CHI"),
    (r"Transactions on Applied Perception", "TAP"),
    (r"SIGGRAPH|Transactions on Graphics", "SIGGRAPH"),
    (r"Intelligent User Interfaces", "IUI"),
    (r"Computer Vision and Pattern Recognition", "CVPR"),
    (r"International Conference on Computer Vision", "ICCV"),
    (r"European Conference on Computer Vision", "ECCV"),
    (r"Robotics: Science and Systems", "RSS"),
    (r"International Conference on Robotics and Automation", "ICRA"),
]
NOT_VENUE = re.compile(r"arxiv|\bcorr\b|zenodo|scholars|repository|e-zone|research portal|ssrn|biorxiv|medrxiv|hal\b|figshare", re.I)
norm = lambda s: re.sub(r"[^a-z0-9]", "", (s or "").lower())


def check_openreview(title):
    q = urllib.parse.quote(title[:150])
    try:
        r = json.loads(get(f"https://api2.openreview.net/notes/search?limit=10&term={q}"))
    except Exception:
        return None
    for n in r.get("notes", []):
        c = n.get("content", {})
        t = (c.get("title") or {}).get("value", "")
        venue = (c.get("venue") or {}).get("value")
        vid = (c.get("venueid") or {}).get("value", "")
        if norm(t) != norm(title) or not venue or NOT_VENUE.search(venue):
            continue
        if re.search(r"submitted|withdrawn|rejected|desk", venue, re.I) or vid.endswith(("/Submission", "/Rejected_Submission", "/Withdrawn_Submission")):
            continue
        return {"venue": venue, "source": "openreview"}
    return None


def check_openalex(title):
    q = urllib.parse.quote(re.sub(r"[,:]", " ", title)[:200])
    try:
        r = json.loads(get(f"https://api.openalex.org/works?per-page=5&filter=title.search:{q}"))
    except Exception:
        return None
    for w in r.get("results", []):
        if norm(w.get("title")) != norm(title):
            continue
        for loc in w.get("locations", []):
            src = (loc.get("source") or {}).get("display_name") or ""
            if not src or NOT_VENUE.search(src):
                continue
            short = next((s for pat, s in VENUE_NAMES if re.search(pat, src, re.I)), src)
            year = w.get("publication_year")
            return {"venue": f"{short} {year}" if year and short != src else short, "source": "openalex"}
    return None


def verify_venue(title):
    return check_openreview(title) or check_openalex(title)


# ---------- commands ----------
def note_props(aid, m, v, fig, topic, themes, status, today):
    """노트 머리말. 관계 필드는 skills/link-notes/SKILL.md 참고."""
    return {
        "type": "paper",
        "arxiv": aid,
        "title": m["title"],
        "authors": m["authors"],
        "published": m["published"],
        "venue": v["venue"] if v else "arXiv",
        "venue_verified": bool(v),
        "venue_source": v["source"] if v else "",
        "venue_claimed": m["comments"],
        "license": m["license"],
        "url": f"https://arxiv.org/abs/{aid}",
        "figure": fig or "",
        "topic": topic or "",
        "themes": [t.strip() for t in (themes or "").split(",") if t.strip()],
        "agentic": False,
        "status": status,
        "rating": None,
        "deep": "",
        "added": today,
        "hook": "",
        "summary_by": "",
        "builds_on": [],
        "compares_with": [],
        "related": [],
        "datasets": [],
        "tags": ["paper"],
    }


def cmd_add(args, cfg):
    vault = cfg["_vault"]
    folder = vault / cfg.get("papers_folder", "papers")
    folder.mkdir(parents=True, exist_ok=True)
    tpl = (cfg["_templates"] / "paper.md").read_text(encoding="utf-8")
    today = dt.date.today().isoformat()
    for item in args.items:
        aid = arxiv_id(item)
        path = folder / f"{aid}.md"
        if path.exists() and not args.force:
            print(f"· {aid} 이미 있어요 → {path.relative_to(vault)}")
            continue
        m = arxiv_meta(aid)
        v = verify_venue(m["title"])
        fig = None
        if cfg.get("figures", True) and not args.no_figure:
            f = fetch_figure(aid, m["version"], vault / cfg.get("figures_folder", "figs"))
            fig = f.relative_to(vault).as_posix() if f else None
        props = note_props(aid, m, v, fig, topic=args.topic, themes=args.themes, status=args.status, today=today)
        fields = {
            "title": m["title"],
            "figure_embed": f"![[{fig}]]" if fig else "",
            "abstract": m["abstract"],
            "authors": ", ".join(m["authors"]),
            "url": props["url"],
        }
        path.write_text(render(tpl, props, fields), encoding="utf-8")
        print(f"+ {aid} {props['venue']}{' (확인됨)' if v else ''} · {m['license'] or '라이선스 미상'} · 그림 {'있음' if fig else '없음'} → {path.relative_to(vault)}")
        time.sleep(1)


def cmd_verify(args, cfg):
    folder = cfg["_vault"] / cfg.get("papers_folder", "papers")
    n = changed = 0
    for path in sorted(folder.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        p = read_props(text)
        if p.get("type") != "paper" or (p.get("venue_verified") and not args.all):
            continue
        title = p.get("title")
        if not title:
            continue
        n += 1
        v = verify_venue(title)
        if v and (v["venue"] != p.get("venue") or not p.get("venue_verified")):
            path.write_text(update_props(text, {"venue": v["venue"], "venue_verified": True, "venue_source": v["source"]}), encoding="utf-8")
            changed += 1
            print(f"✓ {path.stem}: {p.get('venue')} → {v['venue']} ({v['source']})")
        time.sleep(0.5)
    print(f"확인 {n}편, 바뀜 {changed}편")


def cmd_venue(args, cfg):
    """제목들의 학회 채택 여부를 JSON 한 줄씩 출력 (노트는 건드리지 않음)."""
    for t in args.titles:
        print(json.dumps({"title": t, **(verify_venue(t) or {"venue": None, "source": None})}, ensure_ascii=False))
        time.sleep(0.5)


def _load(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cmd_fetch(args, cfg):
    source = _load("source")
    if not source.has_pymupdf():
        print("경고: PyMuPDF가 없어 PDF와 PDF에서 자른 그림을 받지 않는다. 정독·슬라이드 노트에는 그림이 필요하므로 "
              "`uv run --with pymupdf python3 epoche/epoche.py fetch ...`로 다시 실행한다", file=sys.stderr)
    root = Path(args.out) if args.out else HERE.parent / "sources"
    for item in args.items:
        aid = arxiv_id(item)
        ver = arxiv_meta(aid)["version"]
        source.fetch(aid, ver, root / aid if not args.out or len(args.items) > 1 else root, get)
        time.sleep(1)


def cmd_crop(args, cfg):
    source = _load("source")
    box = [float(x) for x in args.box] if args.box else None
    print(source.render(args.pdf, args.page, args.out, box=box, zoom=args.zoom))


def cmd_thumbs(args, cfg):
    source, thumbs = _load("source"), _load("thumbs")
    site = HERE.parent / "site"
    maker = lambda aid, out: thumbs.make_thumb(aid, out, get, source)
    total = 0
    for f in sorted((site / "data").glob("*.json")):
        n = thumbs.add_thumbs(f, site / "img", maker, limit=args.limit, log=print)
        print(f"{f.name}: 썸네일 {n}개")
        total += n
    if not source.has_pymupdf():
        print("PyMuPDF가 없어 HTML 그림만 썼다. 그림이 빠진 논문은 python3 -m pip install pymupdf 후 다시 실행")


def cmd_check(args, cfg):
    check = _load("check_note")
    bad = 0
    for f in args.notes:
        bad += check.report(Path(f), kind=args.kind)
    sys.exit(1 if bad else 0)


def main():
    ap = argparse.ArgumentParser(prog="epoche", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="arXiv 논문을 노트로 추가")
    a.add_argument("items", nargs="+", help="arXiv 번호나 링크")
    a.add_argument("--themes", help="쉼표로 구분한 테마 ID (예: T2,T8)")
    a.add_argument("--topic", help="주제 폴더 이름 (예: World Models)")
    a.add_argument("--status", default="inbox")
    a.add_argument("--no-figure", action="store_true")
    a.add_argument("--force", action="store_true", help="이미 있는 노트를 덮어쓰기")
    v = sub.add_parser("verify", help="학회 채택 여부 다시 확인")
    v.add_argument("--all", action="store_true", help="이미 확인된 노트도 다시 확인")
    w = sub.add_parser("venue", help="제목으로 학회 채택 여부만 확인 (노트 없이)")
    w.add_argument("titles", nargs="+")
    f = sub.add_parser("fetch", help="본문·그림을 로컬 사본으로 받기 (sources/<id>/)")
    f.add_argument("items", nargs="+", help="arXiv 번호나 링크")
    f.add_argument("--out", help="저장할 폴더 (기본: 저장소의 sources/<id>/)")
    r = sub.add_parser("crop", help="PDF 쪽 전체나 일부를 그림으로 (PyMuPDF 필요). 자동으로 잘린 그림을 고칠 때")
    r.add_argument("pdf")
    r.add_argument("page", type=int, help="1부터 센 쪽 번호")
    r.add_argument("out")
    r.add_argument("box", nargs="*", help="x0 y0 x1 y1: 쪽 크기에 대한 0~1 비율. 없으면 쪽 전체")
    r.add_argument("--zoom", type=float, default=3)
    t = sub.add_parser("thumbs", help="사이트 논문 카드 썸네일을 site/img/에 만든다 (로컬만, 커밋 안 됨)")
    t.add_argument("--limit", type=int, help="파일마다 최대 몇 편")
    c = sub.add_parser("check", help="노트가 skill 규칙을 지켰는지 검사 (어기면 종료 코드 1)")
    c.add_argument("notes", nargs="+")
    c.add_argument("--kind", choices=["auto", "paper", "deep"], default="auto")
    args = ap.parse_args()
    cfg = load_config(args.config)
    {"add": cmd_add, "verify": cmd_verify, "venue": cmd_venue, "fetch": cmd_fetch, "crop": cmd_crop, "thumbs": cmd_thumbs, "check": cmd_check}[args.cmd](args, cfg)


if __name__ == "__main__":
    main()
