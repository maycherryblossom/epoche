"""노트가 skills/paper-note, skills/deep-note 규칙을 지켰는지 검사한다 (표준 라이브러리만).

  python3 epoche/epoche.py check 노트.md [--kind paper|deep]

ERROR는 고쳐야 하는 것, WARN은 확인할 것. ERROR가 하나라도 있으면 종료 코드 1.
에이전트는 노트를 쓴 뒤 이 검사가 ERROR 없이 끝날 때까지 고친다.
문장의 질까지 판단하지는 못한다. 형식, 분량, 금지 표현, 빠진 그림만 본다.
"""
import re
from pathlib import Path

BANNED = ["본 논문은", "본 연구는", "획기적", "혁신적", "게임 체인저", "압도적", "주목하자", "주목할 만", "핵심이다",
          "읽는 법", "골라 쓴다", "해 보자", "살펴보자", "알아보자", "~을 제안한다", "것이 가능하다", "💡"]
HAEYO = re.compile(r"(?:해요|에요|예요|어요|아요|네요|지요|거든요|는데요|래요|세요)[.!?]?(?:\s|$)")
PLACEHOLDER = re.compile(r"<[^<>\n]*[가-힣][^<>\n]*>")
ENGLISH_RUN = re.compile(r"(?:[A-Za-z][A-Za-z'\-]*[,;:]?\s+){14,}[A-Za-z]")

PAPER_SECTIONS = ["한 줄", "요약", "핵심 정리", "데이터셋", "관계", "왜 볼 만한가"]
PAPER_ROWS = ["문제", "입력 → 출력", "방법", "학습", "평가", "주요 결과", "공개", "한계"]
SUMMARY_RANGE = (450, 700)
VAGUE = ["향상", "개선됨", "우수", "좋음", "뛰어남", "높음", "낮음", "효과적"]
NUM_CELL = re.compile(r"^[\s*~≈<>+\-−–]*\d[\d.,]*\s*(?:%|%p|[a-zA-Z가-힣/]{0,4})?[\s*]*(?:/\s*[\d.,]+[\s*%]*)*(?:\([^)]*\))?\s*$")
TABLE_REF = re.compile(r"Tables?\.?\s+(\d+)(?:\s*(?:[–\-~]|to|and|,|&|및|와|과)\s*(\d+))?")


def split_front(text):
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            return text[4:end], text[end + 4:].lstrip("\n")
    return "", text


def props(front):
    out = {}
    for line in front.splitlines():
        m = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
        if m:
            out[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return out


def prose_lines(body):
    """검사할 줄: 코드 블록과 원문 인용(> [!quote]) 블록, 표 머리 구분선은 뺀다."""
    out, in_code, in_quote = [], False, False
    for i, line in enumerate(body.splitlines(), start=1):
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if line.startswith("> [!quote]"):
            in_quote = True
            continue
        if in_quote:
            if line.startswith(">"):
                continue
            in_quote = False
        out.append((i, line))
    return out


def sections(body):
    """## 제목 → 본문. 제목의 번호(1.)와 괄호 꼬리는 그대로 둔다."""
    out, cur = {}, None
    for line in body.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            cur = m.group(1)
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def tables(body):
    """마크다운 표 → [(시작 행 번호, 머리 칸, [본문 행 칸])]. 원문 인용 블록과 코드 블록 안은 뺀다."""
    out, cur = [], None
    for no, line in prose_lines(body):
        t = line.strip()
        if t.startswith("|"):
            cells = [c.strip() for c in t.strip("|").split("|")]
            if cur is None:
                cur = (no, cells, [])
            elif set(t) <= set("|-: "):
                continue
            else:
                cur[2].append(cells)
        elif cur is not None:
            out.append(cur)
            cur = None
    if cur is not None:
        out.append(cur)
    return out


def _tables(body, kind):
    res = []
    for no, head, rows in tables(body):
        for r in rows:
            for c in r:
                plain = c.replace("*", "").strip()
                if len(plain) <= 15 and not re.search(r"\d", plain) and any(v in plain for v in VAGUE):
                    res.append(("WARN", f"{no}행 표: '{plain}' 칸. 수치·모델명·설정처럼 구체 값으로 쓴다"))
        if kind != "deep" or len(rows) < 2:
            continue
        body_cells = [c for r in rows for c in r[1:]]
        nums = sum(1 for c in body_cells if NUM_CELL.match(c.replace("**", "")))
        if body_cells and nums / len(body_cells) >= 0.5 and not any(a in " ".join(head) + " ".join(r[0] for r in rows) for a in "↑↓"):
            res.append(("WARN", f"{no}행 표: 수치 표인데 지표 방향(↑/↓)이 없다. 결과 표라면 열 제목에 붙인다"))
    return res


def table_numbers(text):
    out = set()
    for a, b in TABLE_REF.findall(text):
        a = int(a)
        if b and 0 < int(b) - a < 10:
            out.update(range(a, int(b) + 1))
        else:
            out.add(a)
            if b:
                out.add(int(b))
    return out


FIG_ID = r"(?:[A-Z]\.?)?\d+(?:\.\d+)?"  # 3, A1, S2, C.1, 2.4


def fig_range(a, b):
    """'9'–'13', 'A1'–'A3', 'C.1'–'C.4' 같은 그림 번호 범위를 펼친다."""
    if not b:
        return [a]
    ma, mb = re.match(r"(.*?)(\d+)$", a), re.match(r"(.*?)(\d+)$", b)
    if ma and mb and ma.group(1) == mb.group(1) and int(ma.group(2)) <= int(mb.group(2)):
        return [ma.group(1) + str(i) for i in range(int(ma.group(2)), int(mb.group(2)) + 1)]
    return [a, b]


def _source_figures(fm, body, sources):
    aid = props(fm).get("arxiv", "")
    src = Path(sources) / aid / "figures.md" if aid and sources else None
    if not src or not src.exists():
        return []
    paper = re.findall(r"^\|\s*Fig\.\s*(" + FIG_ID + r")\s*\|", src.read_text(encoding="utf-8"), re.M)
    shown = set(re.findall(r"!\[\s*Fig\.\s*(" + FIG_ID + r")", body))
    missing = [f for f in dict.fromkeys(paper) if f not in shown]
    if not missing:
        return []
    return [("ERROR", "원문에 있는데 노트에 넣지 않은 그림: Fig. " + ", ".join(missing)
                      + " (sources/" + aid + "/figures.md 기준). 그림 목록에 적고 본문이나 '## 부록: 원문 부록 그림'에 넣는다")]


def _source_tables(fm, body, sources):
    aid = props(fm).get("arxiv", "")
    src = Path(sources) / aid / "text.md" if aid and sources else None
    if not src or not src.exists():
        return []
    missing = sorted(table_numbers(src.read_text(encoding="utf-8")) - table_numbers(body))
    if not missing:
        return []
    return [("WARN", "원문 Table " + ", ".join(map(str, missing)) + "이 노트에 없다. 본문 표로 옮기거나 '부록: 그림·표 목록'에 적는다")]


def detect_kind(text):
    return "deep" if "> [!abstract]" in text else "paper"


def _common(path, body):
    res = []
    lines = prose_lines(body)
    for no, line in lines:
        for b in BANNED:
            if b.lstrip("~") in line:
                res.append(("ERROR", f"{no}행: 금지 표현 '{b}'"))
        if HAEYO.search(line.replace("|", " ")):
            res.append(("ERROR", f"{no}행: 해요체 문장. ~다 체로 쓴다"))
        if PLACEHOLDER.search(line):
            res.append(("ERROR", f"{no}행: 템플릿 자리표시가 남았다: {PLACEHOLDER.search(line).group(0)[:40]}"))
        clean = re.sub(r"\[[^\]]*\]\([^)]*\)|`[^`]*`|\$[^$]*\$", " ", line)
        if ENGLISH_RUN.search(clean):
            res.append(("WARN", f"{no}행: 긴 영어 문장. 원문을 옮겼다면 다시 쓴다 (인용이면 > [!quote] 블록에)"))
        if "본문 미확인" in line:
            res.append(("WARN", f"{no}행: 본문 미확인. `epoche fetch`로 본문을 받아 다시 쓸 수 있는지 본다"))
    # 그림 파일
    for no, line in lines:
        for target in re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", line) + re.findall(r"!\[\[([^\]|#]+)", line):
            if target.startswith("http"):
                continue
            t = target.replace("%20", " ")
            cands = [path.parent / t] + [p / t for p in path.parents]
            if not any(c.exists() for c in cands):
                res.append(("ERROR", f"{no}행: 그림 파일이 없다: {target}"))
    return res


def _paper(fm, body):
    res = []
    p = props(fm)
    hook = p.get("hook", "")
    if not hook:
        res.append(("ERROR", "머리말 hook이 비었다"))
    elif len(hook) > 40:
        res.append(("WARN", f"hook이 {len(hook)}자다. 25자 안팎으로"))
    if not p.get("summary_by"):
        res.append(("ERROR", "머리말 summary_by가 비었다 (ai 또는 me)"))
    if p.get("status") in ("", "inbox"):
        res.append(("WARN", "status가 아직 inbox다. 다 채웠으면 read"))
    secs = sections(body)
    names = {re.sub(r"^\d+\.\s*", "", k): v for k, v in secs.items()}
    for s in PAPER_SECTIONS:
        if s not in names:
            res.append(("ERROR", f"'## {s}' 절이 없다"))
        elif not names[s].strip():
            res.append(("ERROR", f"'## {s}' 절이 비었다"))
    if "요약" in names:
        n = len(re.sub(r"\s+", "", names["요약"]))
        if not SUMMARY_RANGE[0] <= n <= SUMMARY_RANGE[1]:
            res.append(("ERROR", f"요약이 공백 빼고 {n}자다. {SUMMARY_RANGE[0]}~{SUMMARY_RANGE[1]}자로"))
    if "핵심 정리" in names:
        rows = {}
        for line in names["핵심 정리"].splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 2 and not set(cells[0]) <= set("-: "):
                rows[cells[0]] = cells[1]
        for r in PAPER_ROWS:
            if r not in rows:
                res.append(("ERROR", f"핵심 정리 표에 '{r}' 행이 없다"))
            elif not rows[r]:
                res.append(("ERROR", f"핵심 정리 표의 '{r}' 칸이 비었다"))
        if rows.get("주요 결과") and not re.search(r"\d", rows["주요 결과"]):
            res.append(("WARN", "주요 결과에 수치가 없다. 논문 표·본문의 수치를 비교 대상과 함께"))
    return res


def _deep(fm, body):
    res = []
    if "> [!abstract] 요약" not in body:
        res.append(("ERROR", "'> [!abstract] 요약' 블록이 없다"))
    m = re.search(r"\*\*Key Questions\*\*\s*\n((?:\s*\d+\.\s.*\n?)+)", body)
    nq = len(re.findall(r"^\s*\d+\.\s", m.group(1), re.M)) if m else 0
    if nq < 3:
        res.append(("ERROR", f"Key Questions가 {nq}개다. 3개 이상"))
    heads = re.findall(r"^##\s+(.+)$", body, re.M)
    lim = [h for h in heads if "한계" in h]
    if not lim:
        res.append(("ERROR", "'한계와 검토 사항' 절이 없다"))
    if not any("그림" in h and "목록" in h for h in heads):
        res.append(("ERROR", "'부록: 그림·표 목록' 절이 없다"))
    if not re.search(r"!\[[^\]]*\]\(|!\[\[", body):
        listed = re.findall(r"^\|\s*Fig\.\s*\w+", body, re.M)
        if listed:
            res.append(("ERROR", f"부록 목록에 Fig.가 {len(listed)}개 있는데 본문에 그림이 하나도 없다. "
                                 "PyMuPDF를 붙여 `uv run --with pymupdf python3 epoche/epoche.py fetch <arxiv>`로 그림을 받아 넣는다"))
        elif "그림 없음" not in body:
            res.append(("ERROR", "본문에 그림이 하나도 없다. `epoche fetch`로 받은 그림을 넣거나, 논문에 그림이 없으면 '그림 없음'이라고 적는다"))
    shown = set(re.findall(r"!\[\s*Fig\.\s*(" + FIG_ID + r")", body))
    listed = []
    for a, b in re.findall(r"^\|\s*Figs?\.\s*(" + FIG_ID + r")(?:\s*[–-]\s*(" + FIG_ID + r"))?", body, re.M):
        listed += fig_range(a, b)
    missing = [f for f in dict.fromkeys(listed) if f not in shown]
    if shown and missing:
        res.append(("ERROR", "그림 목록에는 있는데 노트에 넣지 않은 그림: Fig. " + ", ".join(missing)
                             + ". 본문 그림은 본문에, 원문 부록 그림은 '## 부록: 원문 부록 그림'에 넣는다 (alt는 'Fig. N · …')"))
    if lim:
        secs = sections(body)
        rows = [l for l in secs.get(lim[0], "").splitlines() if l.startswith("|") and not set(l) <= set("|-: ")]
        if len(rows) - 1 < 5:
            res.append(("WARN", f"한계 표가 {max(len(rows) - 1, 0)}행이다. 5~8행"))
    return res


SOURCES = Path(__file__).resolve().parent.parent / "sources"


def check(path, kind="auto", sources=SOURCES):
    """sources: `epoche fetch`가 원문을 받아 둔 폴더. 머리말 arxiv의 text.md가 있으면 Table 번호를 대조한다."""
    text = Path(path).read_text(encoding="utf-8")
    fm, body = split_front(text)
    k = detect_kind(text) if kind == "auto" else kind
    res = _common(Path(path), body) + (_deep(fm, body) if k == "deep" else _paper(fm, body)) + _tables(body, k)
    if k == "deep":
        res += _source_tables(fm, body, sources)
        res += _source_figures(fm, body, sources)
    return res


def report(path, kind="auto"):
    res = check(path, kind)
    errs = [m for lvl, m in res if lvl == "ERROR"]
    for lvl, m in res:
        print(f"{lvl:5} {m}")
    print(f"{path}: ERROR {len(errs)}, WARN {len(res) - len(errs)}")
    return len(errs)
