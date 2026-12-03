# AI 에이전트 작업 규칙

이 저장소를 연 AI 에이전트(Claude Code, Codex, Cursor 등)는 이 파일을 먼저 읽는다.

## 할 수 있는 일

| 요청 | 따를 파일 |
|---|---|
| 오늘 뉴스·사용기 모으기 | `prompts/collect-news.md` |
| 오늘 논문 모으기 | `prompts/collect-papers.md` |
| 논문 한 편 해설 노트 쓰기 | `prompts/deep-note.md` |
| 요약 다시 쓰기 | `prompts/write-summary.md` |

모든 글은 `prompts/write-summary.md`를 따른다.

## 규칙

- 관심사(주제, 검색어, 기준 논문, 출처)는 `site/config.json`에서 읽는다. 프롬프트 파일에 적지 않는다.
- 수집은 데이터 파일(`site/data/*.json`, `site/feed.json`, `site/social.json`)만 고친다. 화면 코드와 프롬프트는 사람이 요청할 때만 고친다.
- 데이터 파일은 한 줄에 객체 하나, 최신이 위. 고친 뒤 JSON으로 읽히는지 확인한다.
- 원문을 열어 확인하지 못한 내용은 넣지 않는다. 기억으로 논문·기사를 지어내지 않는다.
- 피규어, PDF, 원문 전문을 저장소에 넣지 않는다.
- 강제 푸시하지 않는다.
- Obsidian 볼트의 기존 노트를 바꿀 때는 바뀔 내용을 먼저 보여 주고, 되돌릴 수 있게 한다.
