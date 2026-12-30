"""공유 목록 (표준 라이브러리만).

공유 목록(list/)은 수집한 항목의 사실 정보만 담는다: 날짜, 분류, 제목, 저자, 출처, 링크.
종류: 논문(학회·arXiv, TAP, CHI, SIGGRAPH), 스타트업, 뉴스, 사용기.
뉴스·사용기 제목은 수집할 때 새로 쓴 한 줄이다 (기사 원제목을 옮긴 것이 아니다).
요약·썸네일은 넣지 않는다. 그 부분은 받는 쪽 에이전트가
skills/fill-from-list/SKILL.md대로 원문을 열어 직접 채운다.

  python3 scripts/shared_list.py export --site <내 site 폴더> --out list    # 목록 만들기 (공유하는 쪽)
  python3 scripts/shared_list.py todo --out todo.json                        # 내 데이터에 없는 것 (받는 쪽)
  python3 scripts/shared_list.py skip <url...> --reason "관심사 밖"             # 넣지 않기로 한 것 기록 (다시 안 나온다)
"""
import argparse, json, sys
from pathlib import Path

# 공유 목록에 남기는 필드. 여기 없는 필드는 모두 버린다.
# 주제 태그(tg)는 만든 사람의 config에 묶여 있어 넣지 않는다. 받는 쪽이 자기 config로 붙인다.
PAPER = ("d", "th", "t", "au", "v", "url", "ag")
STARTUP = ("d", "th", "nm", "tp", "t", "au", "v", "url", "ag")
FEED = ("d", "th", "who", "title", "src", "url", "ag")
# 목록 이름 → (내 사이트 데이터 파일(site 폴더 기준), 남기는 필드)
LISTS = {
    "papers": ("data/papers-etc.json", PAPER),
    "papers-tap": ("data/papers-tap.json", PAPER),
    "papers-chi": ("data/papers-chi.json", PAPER),
    "papers-siggraph": ("data/papers-siggraph.json", PAPER),
    "startups": ("data/startups.json", STARTUP),
    "feed": ("feed.json", FEED),
    "social": ("social.json", ("d", "th", "pf", "who", "title", "src", "url", "ag")),
}
KEEP = {k: v[1] for k, v in LISTS.items()}
SITE_FILES = {k: v[0] for k, v in LISTS.items()}


def strip(kind, item):
    return {k: item[k] for k in KEEP[kind] if k in item}


def dump(items):
    """한 줄에 객체 하나인 JSON 배열."""
    rows = [json.dumps(x, ensure_ascii=False) for x in items]
    return "[\n" + ",\n".join(rows) + "\n]\n"


def load(path):
    p = Path(path)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def export(site, out):
    site, out = Path(site), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for kind, rel in SITE_FILES.items():
        if not (site / rel).exists():
            continue
        items = [strip(kind, x) for x in load(site / rel) if x.get("url")]
        items.sort(key=lambda x: x.get("d", ""), reverse=True)
        (out / f"{kind}.json").write_text(dump(items), encoding="utf-8")
        print(f"{kind}: {len(items)}건 → {out / f'{kind}.json'}")


def load_skipped(path):
    return {x["url"] for x in load(path) if x.get("url")}


def add_skipped(path, urls, reason=""):
    """넣지 않기로 한 url을 기록한다. 다음 todo에서 빠진다."""
    items = load(path)
    have = {x.get("url") for x in items}
    for u in urls:
        if u not in have:
            items.append({"url": u, "reason": reason})
            have.add(u)
    Path(path).write_text(dump(items), encoding="utf-8")


def todo(listed, mine, since=None, skipped=()):
    # 스타트업은 여러 곳이 같은 소개 페이지를 링크하므로 이름(nm)까지 본다
    have, skipped = {(x.get("url"), x.get("nm")) for x in mine}, set(skipped)
    res = []
    for x in listed:
        if (x.get("url"), x.get("nm")) in have or x.get("url") in skipped:
            continue
        if since and x.get("d", "") < since:
            continue
        res.append(x)
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description="공유 목록 만들기·받기")
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export", help="내 사이트 데이터에서 공유 목록을 만든다 (요약·썸네일 제외)")
    e.add_argument("--site", required=True)
    e.add_argument("--out", default="list")
    t = sub.add_parser("todo", help="공유 목록 중 내 데이터에 없는 항목")
    t.add_argument("--list", default="list")
    t.add_argument("--site", default="site")
    t.add_argument("--since", help="이 날짜(YYYY-MM-DD) 이후만")
    t.add_argument("--out", help="결과 JSON 파일 (없으면 화면에)")
    t.add_argument("--skipped", default="skipped.json", help="넣지 않기로 한 url 기록 (기본: skipped.json)")
    k = sub.add_parser("skip", help="넣지 않기로 한 url을 기록 (다음 todo에서 빠진다)")
    k.add_argument("urls", nargs="+")
    k.add_argument("--reason", default="")
    k.add_argument("--skipped", default="skipped.json")
    a = ap.parse_args(argv)
    if a.cmd == "export":
        export(a.site, a.out)
        return
    if a.cmd == "skip":
        add_skipped(a.skipped, a.urls, a.reason)
        print(f"{len(a.urls)}건 기록 → {a.skipped}", file=sys.stderr)
        return
    skipped = load_skipped(a.skipped)
    res = {}
    for kind, rel in SITE_FILES.items():
        res[kind] = todo(load(Path(a.list) / f"{kind}.json"), load(Path(a.site) / rel), a.since, skipped)
    text = json.dumps(res, ensure_ascii=False, indent=1)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text + "\n")
    print(" · ".join(f"{k} {len(v)}건" for k, v in res.items()), file=sys.stderr)


if __name__ == "__main__":
    main()
