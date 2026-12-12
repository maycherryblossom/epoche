# AI 에이전트 작업 규칙

이 저장소를 연 AI 에이전트(Claude Code, Codex, Gemini CLI, Cursor, Copilot 등)는 이 파일을 먼저 읽는다.

## skill

작업 규칙은 `skills/<이름>/SKILL.md`에 있다. [Agent Skills](https://agentskills.io) 형식(머리말에 `name`, `description`)이라, skill을 지원하는 에이전트는 알아서 찾아 쓰고, 지원하지 않는 에이전트도 아래 표를 보고 해당 파일을 읽으면 같은 규칙으로 일한다. **규칙은 `skills/`에 한 벌만 있다.** 에이전트별 폴더(`.claude/skills`, `.agents/skills`)는 이 폴더를 가리키는 링크다.

| 요청 | skill |
|---|---|
| 오늘 뉴스·사용기 모으기 | `skills/collect-news/SKILL.md` |
| 오늘 논문 모으기 | `skills/collect-papers/SKILL.md` |
| 공유 목록(`list/`)에서 내 데이터 채우기 | `skills/fill-from-list/SKILL.md` |
| 짧은 요약 쓰기·다시 쓰기 (사이트) | `skills/write-summary/SKILL.md` |
| 받은함 논문 노트 채우기 (정리 노트) | `skills/paper-note/SKILL.md` |
| 논문 한 편 깊게 읽기 노트 | `skills/deep-note/SKILL.md` |
| 논문 한 편 발표용 슬라이드 노트 (Marp) | `skills/slide-note/SKILL.md` |
| 데이터셋 노트·목록·비교 | `skills/dataset-note/SKILL.md` |
| 데이터셋 하나 깊게 읽기 노트 (주석 파일 직접 세기 포함) | `skills/dataset-deep-note/SKILL.md` |
| 주제 서베이 (분류, 읽을 순서, 비교, 제품) | `skills/topic-survey/SKILL.md` |
| 노트 사이 관계, 함께 고치기, 점검 | `skills/link-notes/SKILL.md` |

- 모든 글은 `write-summary`의 말투·수치·주장 주체 규칙을 따른다.
- 볼트 노트를 쓴 뒤에는 `link-notes`의 "함께 고치기"를 따른다.

## 규칙

- 관심사(주제, 검색어, 기준 논문, 출처)는 `site/config.json`에서 읽는다. skill 파일에 적지 않는다.
- 볼트 위치는 `epoche/epoche.toml`(`vault`, `papers_folder`)에서 읽는다. skill의 `<papers>`가 이 경로다.
- 수집은 데이터 파일(`site/data/*.json`, `site/feed.json`, `site/social.json`)만 고친다. `list/`는 `scripts/shared_list.py export`로만 만든다(사람이 손으로 고치지 않는다). 화면 코드와 skill은 사람이 요청할 때만 고친다.
- 데이터 파일은 한 줄에 객체 하나, 최신이 위. 고친 뒤 JSON으로 읽히는지 확인한다.
- 원문을 열어 확인하지 못한 내용은 넣지 않는다. 기억으로 논문·기사를 지어내지 않는다.
- 피규어, PDF, 원문 전문을 저장소에 넣지 않는다.
- 논문 노트(`paper-note`, `deep-note`)를 쓸 때는 웹을 직접 읽기 전에 `python3 epoche/epoche.py fetch <arxiv>`로 본문·그림을 `sources/<arxiv>/`에 받고, 쓴 뒤에는 `python3 epoche/epoche.py check <노트>`가 ERROR 없이 끝날 때까지 고친다. 각 skill 폴더의 `example.md`가 기준 노트다.
- 강제 푸시하지 않는다.
- Obsidian 볼트의 기존 노트를 바꿀 때는 바뀔 내용을 먼저 보여 주고, 되돌릴 수 있게 한다. 새로 만든 파일은 목록으로 알린다.
