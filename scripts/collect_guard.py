"""매일 수집 검사기 (표준 라이브러리만). automation/collect.sh가 에이전트 실행 전후에 부른다.

에이전트는 웹 글을 읽으므로 속을 수 있다고 본다. 이 검사기는 에이전트가 고칠 수 없는 사본으로 실행된다.

  collect_guard.py check -- <허용 파일...>     바뀐 허용 파일을 한 줄씩 출력. 허용 밖 변경이 있으면 종료 코드 2
  collect_guard.py urls <파일> <출력.json>      에이전트 실행 전 url 목록 저장
  collect_guard.py venues <파일> <전.json> --epoche <epoche.py>   새 논문의 학회를 직접 확인해 v를 고침
"""
import argparse, importlib.util, json, subprocess, sys
from collections import Counter
from pathlib import Path


def parse_status(raw):
    """`git status --porcelain=v1 -z --untracked-files=all --ignored` → 경로 목록 (이름 변경은 두 경로 모두)."""
    parts = raw.split(b"\0")
    paths, i = [], 0
    while i < len(parts):
        e = parts[i]
        i += 1
        if len(e) < 4:
            continue
        code, path = e[:2].decode(), e[3:].decode("utf-8", "surrogateescape")
        paths.append(path)
        if code[0] in "RC" or code[1] in "RC":
            if i < len(parts) and parts[i]:
                paths.append(parts[i].decode("utf-8", "surrogateescape"))
            i += 1
    return paths


def check(raw, allowed):
    """(바뀐 허용 파일, 허용 밖 경로). 비교는 문자열 그대로 한다(패턴 아님)."""
    ok = set(allowed)
    changed, bad = [], []
    for p in parse_status(raw):
        (changed if p in ok else bad).append(p)
    return sorted(set(changed)), bad


def validate(files):
    """JSON 배열로 읽히고 url이 겹치지 않으면 None, 아니면 오류 문장."""
    for f in files:
        try:
            d = json.loads(Path(f).read_text(encoding="utf-8"))
        except Exception as e:
            return f"{f}: JSON 오류 {e}"
        if not isinstance(d, list):
            return f"{f}: 배열이 아님"
        dup = [u for u, n in Counter(x.get("url") for x in d if isinstance(x, dict) and x.get("url")).items() if n > 1]
        if dup:
            return f"{f}: 중복 url {dup[:3]}"
    return None


def fix_venues(path, before_urls, verify):
    """새로 들어온 논문의 v를 직접 확인한 학회로 바꾼다(확인 안 되면 arXiv). 고친 항목 수."""
    p = Path(path)
    items = json.loads(p.read_text(encoding="utf-8"))
    n = 0
    for x in items:
        if x.get("url") in before_urls:
            continue
        v = verify(x.get("t", ""))
        new = v["venue"] if v and v.get("venue") else "arXiv"
        if x.get("v") != new:
            x["v"] = new
        n += 1
    p.write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in items) + "\n]\n", encoding="utf-8")
    return n


def _git_status():
    return subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false", "-c", "core.quotePath=false",
         "status", "--porcelain=v1", "-z", "--untracked-files=all", "--ignored"],
        check=True, capture_output=True).stdout


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("allowed", nargs="+")
    u = sub.add_parser("urls")
    u.add_argument("file")
    u.add_argument("out")
    v = sub.add_parser("venues")
    v.add_argument("file")
    v.add_argument("before")
    v.add_argument("--epoche", required=True)
    a = ap.parse_args(argv)

    if a.cmd == "check":
        changed, bad = check(_git_status(), a.allowed)
        if bad:
            print("허용 밖 변경: " + " ".join(bad[:10]), file=sys.stderr)
            return 2
        err = validate(changed)
        if err:
            print(err, file=sys.stderr)
            return 3
        sys.stdout.write("".join(f + "\n" for f in changed))
        return 0
    if a.cmd == "urls":
        items = json.loads(Path(a.file).read_text(encoding="utf-8"))
        Path(a.out).write_text(json.dumps([x.get("url") for x in items]), encoding="utf-8")
        return 0
    if a.cmd == "venues":
        spec = importlib.util.spec_from_file_location("epoche_cli", a.epoche)
        ep = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ep)
        before = set(json.loads(Path(a.before).read_text(encoding="utf-8")))
        print(f"학회 확인: 새 논문 {fix_venues(a.file, before, ep.verify_venue)}건", file=sys.stderr)
        return 0


if __name__ == "__main__":
    sys.exit(main())
