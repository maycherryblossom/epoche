#!/bin/bash
# 매일 수집 예시: 뉴스·사용기 → 논문 순서로 CLI 에이전트를 한 번씩 돌린다.
# 저장소를 따로 하나 더 clone해 두고(내 작업 폴더와 분리) 그 경로를 REPO에 적는다.
# 사용:  REPO=~/radar-collector AGENT=claude bash automation/collect.sh   (AGENT: claude, codex, gemini)
# 예약:  macOS는 automation/launchd.example.plist, Linux는 cron (README 참고)
set -u
REPO="${REPO:?REPO에 수집용 clone 경로를 적어 주세요}"
LOCK="${TMPDIR:-/tmp}/epoche-collect.lock"
echo "== $(date '+%F %T') 매일 수집 시작"

mkdir "$LOCK" 2>/dev/null || { echo "이미 실행 중이라 건너뜀"; exit 0; }
trap 'rmdir "$LOCK"' EXIT
cd "$REPO" || exit 1

AGENT="${AGENT:-claude}"   # claude | codex | gemini — 쓰는 CLI 에이전트

run() {  # $1 = 이름, $2 = skill 파일, 나머지 = 추가 도구(Claude Code만)
  local name="$1" skill="$2"; shift 2
  local msg="$skill 를 처음부터 끝까지 읽고 그대로 따라 오늘 수집을 해 줘. 커밋한 뒤 git push origin main 하고, 거부되면 git pull --rebase origin main 한 번 후 다시 푸시해(강제 푸시 금지). 끝나면 한국어로 짧게 보고해."
  echo "-- $(date '+%T') $name 시작 ($AGENT)"
  git checkout -q main && git fetch -q origin main && git reset -q --hard origin/main || { echo "git 최신화 실패"; return 1; }
  # 세 에이전트 모두 같은 skill 파일을 읽는다. 권한·네트워크 플래그는 각 도구 문서를 보고 내 환경에 맞게 고친다.
  # 뉴스 수집은 웹을 열어야 하니 웹 검색·가져오기가 허용되어 있어야 한다.
  case "$AGENT" in
    claude) claude -p "$msg" --permission-mode acceptEdits \
              --allowedTools "Bash(python3:*)" "Bash(git:*)" "Bash(date:*)" Read Edit Write Glob Grep "$@" \
              --max-turns 120 ;;
    # 웹에서 읽은 글이 에이전트에게 명령을 심을 수 있으니, 모든 명령을 자동 승인하는 모드(--yolo 등)는 쓰지 않는다.
    # 샌드박스 안에서 파일 편집만 자동 승인한다. 샌드박스가 네트워크를 막으면 git push는 실패하니, 그때는 push만 스크립트에서 따로 한다.
    codex)  codex exec --sandbox workspace-write "$msg" ;;
    gemini) gemini -p "$msg" --sandbox --approval-mode auto_edit ;;
    *)      echo "AGENT는 claude, codex, gemini 중 하나"; return 1 ;;
  esac
  echo "-- $(date '+%T') $name 끝 (코드 $?)"
}

run "뉴스·사용기" skills/collect-news/SKILL.md WebFetch WebSearch
run "논문" skills/collect-papers/SKILL.md

echo "== $(date '+%F %T') 끝"
