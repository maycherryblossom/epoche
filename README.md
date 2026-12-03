# epochē

매일 나오는 논문·뉴스·사용기를 **내 관심사대로** 모아, 한 화면에서 훑고 Obsidian으로 옮겨 정리하는 틀이에요. 모으고 요약하는 일은 각자 쓰는 AI 에이전트(Claude Code, Codex 등)가 이 저장소의 프롬프트를 읽고 해요.

- **관심사는 설정 한 파일**(`site/config.json`)에만 있어요. 코드와 프롬프트는 고치지 않아도 돼요.
- **결정적인 일은 스크립트**가 해요: arXiv 후보 모으기, 학회 채택 확인, Obsidian 노트 만들기.
- **판단과 글쓰기는 AI**가 해요: 고르기, 요약 쓰기. 규칙은 `prompts/`에 있어요.
- 의존성 없음: Python 3.11+ 표준 라이브러리, 브라우저, (선택) Node 18+로 테스트.

> 이 저장소의 예시 설정과 데이터는 한 사람의 관심사(먼저 말하는 영상 비서, world model, 에이전트, 스마트 안경 등)예요. 내 것으로 바꿔 쓰세요.

## 구성

```
site/                 화면 (정적 HTML, 데이터는 JSON에서 읽음)
  config.json         ← 내 관심사: 탭, 주제와 핵심어, 수집 검색어·기준 논문·출처, Obsidian 볼트
  data/papers-etc.json, feed.json, social.json   예시 데이터 몇 건
prompts/
  collect-news.md     매일 뉴스·사용기 수집 규칙
  collect-papers.md   매일 논문 수집 규칙
  write-summary.md    요약 쓰기 규칙 (모든 수집이 따름)
  deep-note.md        논문 한 편을 Obsidian 해설 노트로 쓰는 규칙
scripts/paper_candidates.py   arXiv 검색 + 기준 논문 인용·추천 따라가기 → 후보 JSON
epoche/epoche.py      Obsidian 논문 노트 만들기, 학회 채택 확인
automation/           매일 자동 실행 예시 (셸 스크립트, macOS launchd)
```

## 5분 시작

```bash
git clone https://github.com/<you>/epoche && cd epoche
python3 -m http.server -d site 8000      # http://localhost:8000 에서 예시 화면
```

1. `site/config.json`을 내 관심사로 고쳐요.
   - `topics`: 화면에서 거를 주제와 핵심어
   - `collect.papers.queries`: arXiv 검색어 (`abs:"world model" AND abs:egocentric` 같은 arXiv API 문법)
   - `collect.papers.seeds`: 기준 논문 arXiv 번호. 이 논문을 인용한 논문과 비슷한 논문을 따라가요. 제목에 핵심어가 없는 논문을 잡는 데 중요해요.
   - `collect.news`: 관심 분야 한 줄, 볼 출처, 검색어
   - `inbox`: 내 Obsidian 볼트 이름과 받은함 폴더
2. 예시 데이터(`site/data/papers-etc.json`, `site/feed.json`, `site/social.json`)를 `[]`로 비워요.
3. AI 에이전트에게 이렇게 말해요:
   - "`prompts/collect-news.md`대로 오늘 뉴스·사용기 모아 줘"
   - "`prompts/collect-papers.md`대로 오늘 논문 모아 줘"

처음 기준 논문을 넣었으면 `python3 scripts/paper_candidates.py --days 400 --out /tmp/c.json`으로 한 번 넓게 훑어요.

## Obsidian으로 옮기기

- 화면의 논문 항목에서 **받은함에 담기**를 누르면 `obsidian://` 링크로 볼트 받은함에 노트가 생겨요(볼트는 `config.json`의 `inbox`).
- 더 자세한 노트는 `epoche`로 만들어요. 메타데이터, 라이선스, 학회 확인, 첫 피규어(내 볼트에만 저장)를 채워요.
  ```bash
  cp epoche/epoche.example.toml epoche/epoche.toml   # 볼트 경로 적기 (git에 안 올라감)
  python3 epoche/epoche.py add 2611.33764
  python3 epoche/epoche.py venue "논문 제목"
  ```
- 논문 한 편을 깊이 읽을 때는 "`prompts/deep-note.md`대로 2611.33764 해설 노트 써 줘".

## 매일 자동으로

수집용 clone을 하나 더 두고(내 작업 폴더와 분리) 예약 실행해요.

```bash
git clone <내 저장소> ~/radar-collector
REPO=~/radar-collector bash automation/collect.sh
```

- macOS: `automation/launchd.example.plist`의 주석대로.
- Linux: `45 7 * * * REPO=$HOME/radar-collector bash $HOME/radar-collector/automation/collect.sh >> $HOME/epoche.log 2>&1`
- 클라우드 에이전트에서 돌릴 때는 네트워크 허용이 필요해요: `export.arxiv.org`, `api.semanticscholar.org`, `api2.openreview.net`, `api.openalex.org`, `hn.algolia.com`, `news.hada.io`, 그리고 읽을 뉴스 사이트들. 허용 목록이 좁으면 검색 결과 조각만으로 쓰게 되니, 원문을 열 수 있는 로컬 실행을 권해요.

## 지키는 것

- **피규어·PDF는 저장소에 올리지 않아요.** 논문마다 라이선스가 달라요. 각자 로컬 볼트에만 받아요.
- **요약은 다시 써요.** 초록·기사 문장을 옮기거나 그대로 번역하지 않아요.
- 확인된 학회만 학회명으로 써요. 저자 표기만 있으면 `arXiv`로 두고 요약 끝에 단서를 달아요.
- 공개되지 않은 정보는 넣지 않아요.

## 테스트

```bash
node --test site/tests/inbox.test.mjs site/tests/items.test.mjs
python3 -m unittest scripts/test_paper_candidates.py
```

## 라이선스

- 코드(`site/*.js`, `site/*.html`, `site/*.css`, `scripts/`, `epoche/`, `automation/`): MIT, [LICENSE](LICENSE)
- 문서·프롬프트(`prompts/`, `README.md`, `AGENTS.md`)와 예시 데이터의 요약 글: CC BY 4.0, [LICENSE-docs](LICENSE-docs)
- 예시 데이터가 가리키는 논문·기사 자체의 권리는 각 원저자에게 있어요.
