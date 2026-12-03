#!/usr/bin/env python3
"""논문 후보 찾기 (표준 라이브러리만). 고르기·요약은 AI가 skills/collect-papers/SKILL.md대로 한다.

  python3 scripts/paper_candidates.py                 # 최근 N일, 설정의 검색어 + 기준 논문
  python3 scripts/paper_candidates.py --days 400      # 지난 논문까지 한 번 훑기(백필)
  python3 scripts/paper_candidates.py --out /tmp/c.json

검색어와 기준 논문은 site/config.json의 "collect.papers"에서 읽는다(관심사는 설정, 방법은 코드).
이미 사이트에 있는 논문(site/data/papers-*.json의 arXiv 번호·제목)은 뺀다.

두 갈래로 찾는다.
  1) arXiv 검색: 검색어마다 최신순으로 받아 기간 안의 것만
  2) 기준 논문 따라가기: Semantic Scholar에서 기준 논문을 인용한 논문과 비슷한 논문
     → 이름에 핵심어가 없어도(예: StreamBridge) 같은 흐름의 논문을 잡는다

필요한 네트워크 호스트: export.arxiv.org, api.semanticscholar.org
"""
import argparse, datetime as dt, json, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
UA = "research-radar/0.1 (paper candidates)"
ATOM = {"a": "http://www.w3.org/2005/Atom"}


def get(url, tries=3, pause=3.0):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:
            if i == tries - 1:
                return None
            time.sleep(pause * (i + 1))


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", str(t or "").lower()).strip()


def arxiv_id(s):
    m = re.search(r"(\d{4}\.\d{4,5})", str(s or ""))
    return m.group(1) if m else ""


def known_papers(site=SITE):
    """사이트에 이미 있는 논문의 arXiv 번호와 정규화한 제목."""
    ids, titles = set(), set()
    for f in sorted((site / "data").glob("papers-*.json")):
        for d in json.loads(f.read_text(encoding="utf-8")):
            if not isinstance(d, dict):
                continue
            a = arxiv_id(d.get("url")) or arxiv_id(d.get("f"))
            if a:
                ids.add(a)
            if d.get("t"):
                titles.add(norm_title(d["t"]))
    return ids, titles


def parse_atom(xml_text):
    """arXiv API Atom → [{arxiv, title, published, authors, abstract, url}]"""
    out = []
    if not xml_text:
        return out
    root = ET.fromstring(xml_text)
    for e in root.findall("a:entry", ATOM):
        aid = arxiv_id(e.findtext("a:id", "", ATOM))
        if not aid:
            continue
        out.append({
            "arxiv": aid,
            "title": " ".join(e.findtext("a:title", "", ATOM).split()),
            "published": e.findtext("a:published", "", ATOM)[:10],
            "authors": [a.findtext("a:name", "", ATOM) for a in e.findall("a:author", ATOM)],
            "abstract": " ".join(e.findtext("a:summary", "", ATOM).split()),
            "url": f"https://arxiv.org/abs/{aid}",
        })
    return out


def search_arxiv(query, since, limit=50):
    q = urllib.parse.urlencode({"search_query": query, "sortBy": "submittedDate", "sortOrder": "descending",
                                "start": 0, "max_results": limit})
    items = parse_atom(get(f"https://export.arxiv.org/api/query?{q}"))
    time.sleep(3)  # arXiv API: 3초 간격 권장
    return [x for x in items if x["published"] >= since]


def s2_paper(p):
    ext = p.get("externalIds") or {}
    aid = ext.get("ArXiv") or ""
    return {
        "arxiv": aid,
        "title": " ".join(str(p.get("title") or "").split()),
        "published": str(p.get("publicationDate") or p.get("year") or ""),
        "authors": [a.get("name", "") for a in (p.get("authors") or [])],
        "abstract": " ".join(str(p.get("abstract") or "").split()),
        "url": f"https://arxiv.org/abs/{aid}" if aid else (p.get("url") or ""),
        "venue": p.get("venue") or "",
    }


def follow_seed(aid):
    """기준 논문을 인용한 논문 + 비슷한 논문(Semantic Scholar)."""
    f = "title,externalIds,publicationDate,year,authors,abstract,url,venue"
    out = parse_atom(get(f"https://export.arxiv.org/api/query?id_list={aid}"))  # 기준 논문 자체도 없으면 후보
    time.sleep(3)
    t = get(f"https://api.semanticscholar.org/graph/v1/paper/arXiv:{aid}/citations?fields={f}&limit=100")
    if t:
        out += [s2_paper(c.get("citingPaper") or {}) for c in json.loads(t).get("data") or []]
    time.sleep(1.5)
    t = get(f"https://api.semanticscholar.org/recommendations/v1/papers/forpaper/arXiv:{aid}?fields={f}&limit=50")
    if t:
        out += [s2_paper(p) for p in json.loads(t).get("recommendedPapers") or []]
    time.sleep(1.5)
    return [x for x in out if x["title"]]


def merge(groups, ids, titles, since):
    """중복·이미 있는 논문·기간 밖을 빼고, 어디서 찾았는지(why)를 모은다."""
    seen = {}
    for why, items in groups:
        for x in items:
            if x["arxiv"] in ids or norm_title(x["title"]) in titles:
                continue
            if x["published"] and x["published"][:10] < since and not why.startswith("기준"):
                continue
            k = x["arxiv"] or norm_title(x["title"])
            if k in seen:
                if why not in seen[k]["why"]:
                    seen[k]["why"].append(why)
                continue
            seen[k] = dict(x, why=[why], abstract=x["abstract"][:1200])
    return sorted(seen.values(), key=lambda x: (len(x["why"]), x["published"]), reverse=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, help="며칠 전까지 (기본: 설정의 days)")
    ap.add_argument("--out", help="결과 JSON 파일 (없으면 화면)")
    ap.add_argument("--no-seeds", action="store_true")
    args = ap.parse_args()

    cfg = json.loads((SITE / "config.json").read_text(encoding="utf-8")).get("collect", {}).get("papers", {})
    days = args.days or cfg.get("days", 14)
    since = (dt.date.today() - dt.timedelta(days=days)).isoformat()
    ids, titles = known_papers()

    groups = []
    for q in cfg.get("queries", []):
        groups.append((f"검색: {q['name']}", search_arxiv(q["q"], since)))
    if not args.no_seeds:
        for s in cfg.get("seeds", []):
            groups.append((f"기준: {s['name']}", follow_seed(s["arxiv"])))

    cands = merge(groups, ids, titles, since)
    text = json.dumps({"since": since, "count": len(cands), "candidates": cands}, ensure_ascii=False, indent=1)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"{len(cands)}건 → {args.out} (기간 {since}~)")
    else:
        print(text)


if __name__ == "__main__":
    main()
