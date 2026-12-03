#!/bin/bash
# 매일 수집 예시: 뉴스·사용기 → 논문 순서로 CLI 에이전트를 한 번씩 돌린다.
# 저장소를 따로 하나 더 clone해 두고(내 작업 폴더와 분리) 그 경로를 REPO에 적는다.
# 사용:  REPO=~/radar-collector bash automation/collect.sh
# 예약:  macOS는 automation/launchd.example.plist, Linux는 cron (README 참고)
set -u
REPO="${REPO:?REPO에 수집용 clone 경로를 적어 주세요}"
LOCK="${TMPDIR:-/tmp}/epoche-collect.lock"
echo "== $(date '+%F %T') 매일 수집 시작"

mkdir "$LOCK" 2>/dev/null || { echo "이미 실행 중이라 건너뜀"; exit 0; }
trap 'rmdir "$LOCK"' EXIT
cd "$REPO" || exit 1

run() {  # $1 = 이름, $2 = 프롬프트 파일, 나머지 = 추가 도구
  local name="$1" prompt="$2"; shift 2
  echo "-- $(date '+%T') $name 시작"
  git checkout -q main && git fetch -q origin main && git reset -q --hard origin/main || { echo "git 최신화 실패"; return 1; }
  # Claude Code 예시. 다른 CLI 에이전트를 쓰면 이 줄만 바꾼다.
  claude -p "$prompt 를 처음부터 끝까지 읽고 그대로 따라 오늘 수집을 해 줘. 커밋한 뒤 git push origin main 하고, 거부되면 git pull --rebase origin main 한 번 후 다시 푸시해(강제 푸시 금지). 끝나면 한국어로 짧게 보고해." \
    --permission-mode acceptEdits \
    --allowedTools "Bash(python3:*)" "Bash(git:*)" "Bash(date:*)" Read Edit Write Glob Grep "$@" \
    --max-turns 120
  echo "-- $(date '+%T') $name 끝 (코드 $?)"
}

run "뉴스·사용기" prompts/collect-news.md WebFetch WebSearch
run "논문" prompts/collect-papers.md

echo "== $(date '+%F %T') 끝"
