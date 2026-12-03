# epochē

매일 나오는 논문·뉴스·사용기를 한 화면에서 훑고, Obsidian으로 옮겨 지식으로 쌓는 틀이에요. 모으고 쓰는 일은 각자 쓰는 AI 에이전트가 `skills/`의 규칙을 읽고 해요.

- **에이전트를 가리지 않아요.** 규칙은 [Agent Skills](https://agentskills.io) 형식 한 벌이고, Claude Code·Codex·Gemini CLI·Cursor·Copilot이 `AGENTS.md`에서 같은 표를 보고 같은 파일을 읽어요.
- **관심사는 설정 한 파일**(`site/config.json`)에만 있어요.
- **스크립트는 결정적인 일만** 해요(arXiv 후보, 학회 확인, 노트 만들기). 고르기와 글쓰기는 AI가 해요.
- 의존성 없음: Python 3.11+ 표준 라이브러리, 브라우저, (선택) Node 18+.

## 쓰는 방법 세 가지

```bash
git clone https://github.com/<you>/epoche && cd epoche
python3 -m http.server -d site 8000      # http://localhost:8000
```

| 방법 | 하는 일 | 에이전트에게 |
|---|---|---|
| **1. 그냥 보기** | 예시 데이터로 화면만 봐요 | — |
| **2. 공유 목록 쓰기** | 이 저장소가 매일 모은 목록(`list/`)을 받아, 요약만 내 에이전트가 채워요 | "공유 목록에서 채워 줘" |
| **3. 내 관심사로 모으기** | `site/config.json`을 고치고 직접 수집해요 | "오늘 뉴스·사용기 모아 줘", "오늘 논문 모아 줘" |

2와 3은 같이 써도 돼요. 같은 링크는 한 번만 들어가요.

### 2. 공유 목록

`list/papers.json`, `list/feed.json`, `list/social.json`에는 **사실 정보만** 있어요: 날짜, 분류, 논문 제목·저자, 회사·출처, 링크. 요약·뉴스 제목·썸네일은 없어요. 글과 그림은 원문 권리가 얽히니, 받는 쪽 에이전트가 원문을 열어 직접 써요(`fill-from-list` skill).

```bash
git remote add upstream https://github.com/<원본>/epoche     # 처음 한 번
git fetch upstream && git checkout upstream/main -- list/     # 목록만 최신으로
python3 scripts/shared_list.py todo --since 2026-12-01        # 내 데이터에 없는 것
```

### 3. 내 관심사

`site/config.json`에서 고칠 것:
- `topics`: 화면에서 거를 주제와 핵심어
- `collect.papers.queries` / `seeds`: arXiv 검색어, 따라갈 기준 논문(인용·추천)
- `collect.news`: 관심 분야, 볼 출처, 검색어
- `inbox`: Obsidian 볼트 이름과 받은함 폴더

예시 데이터는 `[]`로 비우고 시작해요. 기준 논문을 처음 넣었으면 `python3 scripts/paper_candidates.py --days 400 --out /tmp/c.json`으로 한 번 넓게 훑어요.

## Obsidian으로 쌓기

화면의 **받은함에 담기**나 `epoche add`로 노트를 만들고, 에이전트에게 채우게 해요.

```bash
cp epoche/epoche.example.toml epoche/epoche.toml   # 볼트 경로 (git에 안 올라감)
python3 epoche/epoche.py add 2611.33764
```

| skill | 결과 |
|---|---|
| `paper-note` | 정리 노트: 요약, 문제·방법·평가·결과·한계 표, 데이터셋, 관계 |
| `deep-note` | 깊게 읽기: 절별 해설, 그림, 원문 인용 |
| `dataset-note` | 데이터셋마다 노트 하나 + 전체 목록 + "이 데이터셋을 쓴 노트" |
| `topic-survey` | 주제마다 `00-survey.md`: 분류, 읽을 순서와 상태, 비교 |
| `link-notes` | 관계 필드(`builds_on`, `compares_with`, `related`, `datasets`), 함께 고치기 |

기존 노트를 바꿀 때는 바뀔 내용을 먼저 보여 주고, 되돌릴 수 있게 해요.

## 매일 자동으로

수집용 clone을 따로 두고 예약 실행해요.

```bash
REPO=~/radar-collector AGENT=claude bash automation/collect.sh   # AGENT: claude, codex, gemini
```

macOS는 `automation/launchd.example.plist`, Linux는 cron. 원문을 열 수 있어야 하니 로컬 실행을 권해요(클라우드는 arXiv·Semantic Scholar·OpenReview·OpenAlex·HN·뉴스 사이트 허용 필요).

## 구성

```
site/        화면 + config.json(관심사) + 데이터
list/        공유 목록 (사실 정보만)
skills/      AI 작업 규칙: collect-news, collect-papers, fill-from-list, write-summary,
             paper-note, deep-note, dataset-note, topic-survey, link-notes
AGENTS.md    에이전트 공용 안내 (CLAUDE.md·GEMINI.md가 불러옴, .claude/.agents/skills → skills/)
scripts/     paper_candidates.py(후보), shared_list.py(공유 목록)
epoche/      Obsidian 노트 만들기, 학회 확인
automation/  매일 실행 예시
```

## 지키는 것

- 피규어·PDF·원문 전문은 저장소에 올리지 않아요. 각자 로컬 볼트에만.
- 요약은 다시 써요. 초록·기사 문장을 옮기거나 그대로 번역하지 않아요.
- 확인된 학회만 학회명으로 써요.
- 공개되지 않은 정보는 넣지 않아요.

## 테스트

```bash
node --test site/tests/inbox.test.mjs site/tests/items.test.mjs
python3 -m unittest scripts/test_paper_candidates.py scripts/test_shared_list.py scripts/test_collect_guard.py epoche/test_epoche.py
```

## 라이선스

- 코드(`site/*.js|html|css`, `scripts/`, `epoche/`, `automation/`): MIT, [LICENSE](LICENSE)
- 문서·skill·예시 데이터의 요약 글: CC BY 4.0, [LICENSE-docs](LICENSE-docs)
- `list/`는 서지 정보와 링크 모음이에요. 가리키는 논문·기사의 권리는 각 원저자에게 있어요.
