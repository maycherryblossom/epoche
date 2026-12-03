---
name: collect-news
description: 오늘의 뉴스·사용기를 모아 site/feed.json과 site/social.json에 넣을 때 쓴다. 관심사는 site/config.json의 collect.news에서 읽는다.
---

# 뉴스·사용기 수집 (collect-news)

매일 새 뉴스와 사용기를 찾아 `site/feed.json`(뉴스)과 `site/social.json`(사용기)에 넣는 규칙이다. 어떤 AI 에이전트가 해도 같은 결과가 나오게 쓴다. **무엇에 관심 있는지는 이 파일이 아니라 `site/config.json`에 있다.** 관심사가 바뀌면 설정만 고친다.

## 0. 입력과 출력

- 관심사: `site/config.json`
  - `collect.news.about`: 관심 분야 한 줄
  - `collect.news.sources`: 볼 곳 (`news`, `community`)
  - `collect.news.keywords`: 돌려 쓸 검색어
  - `collect.news.days`: 며칠 전까지 볼지 (기본 3)
  - `collect.news.per_day`: 하루 건수 범위 (`feed`, `social`)
  - `collect.news.exclude`: 넣지 않을 주제
  - `tabs[key=feed].categories`, `tabs[key=social].categories`: 항목 분류 `th`
- 출력: 두 파일 맨 앞에 새 항목 추가

## 1. 무엇을 넣나

**뉴스 (`feed.json`)**, `th`는 config의 분류를 따른다. 기본값:
- A 시나리오: 회사가 공개한 구체적 사용 장면(출시 글, 문서, 데모, 사례). 누가 무엇을 어떤 순서로, 어떤 제한 아래서 하는지 단계별로.
- B 사용기: 블로그·리뷰 사이트·영상의 긴 직접 사용 후기.
- C 딜·뉴스: 계약, 제휴, 투자, 인수, 시범 도입, 주목할 출시, 제품에 직접 영향을 주는 정책.

**사용기 (`social.json`)**, 기본값:
- A 활용법: 따라 할 수 있는 설정·워크플로·프롬프트
- B 후기: 실제로 써 본 평가
- C 문제·토론: 고장, 사고, 커뮤니티 논쟁

실제 사람이 한 일을 쓴 글을 우선한다. 눈에 띄는 댓글 경험도 줄에 넣는다.

## 2. 찾기

1. 두 파일을 먼저 읽고 이미 있는 url과 사건을 확인한다.
2. `sources`와 `keywords`를 돌려 가며 찾는다. 한 모음 사이트에 기대지 않는다.
   - Hacker News: `https://hn.algolia.com/api/v1/search_by_date?query=<검색어>&tags=story&numericFilters=created_at_i><N일 전 unix>,points>30` (`tags=ask_hn`, `show_hn`도). 댓글은 `news.ycombinator.com/item?id=...`
   - GeekNews: `https://news.hada.io/`
   - 열리지 않는 사이트(예: Reddit)는 검색 결과에 실제로 보이는 내용만 쓰고, 차단을 우회하지 않는다.
3. 최근 `days`일 안의 항목만. 같은 사건은 두 파일을 통틀어 한 번만.
4. 1차 출처(회사 발표, 원글)를 우선하고, 원문을 열어 구체적 내용(날짜, 수치, 가격, 제한)을 확인한다. **원문을 못 열고 검색 결과로도 확인이 안 되면 넣지 않는다.**
5. 사소한 것은 뺀다. 애매하면 넣지 않는다.

## 3. 항목 쓰기

```json
{"d":"2026-12-02","th":"C","ag":false,"who":"회사 / 제품","title":"한국어 제목","pts":["첫 줄","둘째 줄"],"src":"출처 이름","url":"https://..."}
```

- 사용기는 `"pf"`(플랫폼 이름: Hacker News, Reddit, X, YouTube, 브런치 등)를 더한다.
- `d`: 실제 사건·게시 날짜.
- `ag`: 사용자를 대신해 스스로 계획하고 행동하는 AI를 다루면 `true`.
- `tg`, `img`는 쓰지 않는다(주제 태그는 사이트가 `topics` 핵심어로 붙인다).
- `title`과 `pts`는 **`skills/write-summary/SKILL.md`의 뉴스·사용기 규칙대로** 쓴다. 원문 문장을 옮기지 않는다. 내기 전 그 파일 4장의 확인 목록을 거친다.

## 4. 저장과 확인

1. 새 항목을 각 파일 **맨 앞**에(최신이 위) 넣는다. 기존 항목은 모두 둔다. 파일 형식(한 줄에 객체 하나)을 지킨다.
2. 확인:
   ```bash
   python3 -c "import json;[json.load(open(f)) for f in ['site/feed.json','site/social.json']];print('ok')"
   ```
3. 커밋 메시지: `피드 업데이트 YYYY-MM-DD`. 두 파일 말고는 건드리지 않는다. 자동 실행(`automation/collect.sh`)에서는 커밋·푸시를 스크립트가 하니 하지 않는다.
4. 작업 보고: 파일별로 넣은 제목, 열리지 않은 사이트, 확인 못 해 뺀 후보.

## 5. 하지 않는 것

- 공개되지 않은 정보, 회사 내부 자료를 쓰지 않는다.
- 특정 회사가 무엇을 해야 한다는 의견을 쓰지 않는다.
- 기사·글 원문을 길게 옮기지 않는다. 이미지를 저장하지 않는다.
- 관심사(출처·검색어)를 이 파일에 적지 않는다. `site/config.json`에 적는다.
