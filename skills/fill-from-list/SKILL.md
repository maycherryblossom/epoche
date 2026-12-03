---
name: fill-from-list
description: 공유 목록(list/)에 있는 논문·뉴스·사용기를 내 사이트 데이터로 가져올 때 쓴다. 목록에는 날짜·분류·링크 같은 사실 정보만 있으니, 원문을 열어 요약과 제목을 write-summary 규칙대로 직접 써서 채운다. 직접 수집(collect-news, collect-papers) 대신 또는 함께 쓴다.
---

# 공유 목록에서 채우기 (fill-from-list)

공유 목록은 누군가 매일 모은 항목의 **사실 정보**다: 날짜(`d`), 분류(`th`), 에이전트 여부(`ag`), 논문 제목·저자·학회(`t`, `au`, `v`), 회사·출처·플랫폼(`who`, `src`, `pf`), 링크(`url`).
요약, 뉴스 제목, 썸네일은 들어 있지 않다. 글과 그림은 저작권과 출처가 얽히므로 **받는 쪽이 원문을 열어 직접 쓰고, 썸네일은 내 컴퓨터에서 만든다.**

## 0. 목록 최신화

- 목록 파일(한 줄에 객체 하나, 최신이 위)과 넣을 곳:

| 목록 | 내 데이터 파일 | 종류 |
|---|---|---|
| `list/papers.json` | `site/data/papers-etc.json` | 학회·arXiv 논문 (매일 수집) |
| `list/papers-tap.json` | `site/data/papers-tap.json` | ACM TAP 논문 |
| `list/papers-chi.json` | `site/data/papers-chi.json` | CHI 2026 논문 |
| `list/papers-siggraph.json` | `site/data/papers-siggraph.json` | SIGGRAPH 논문 |
| `list/startups.json` | `site/data/startups.json` | 스타트업 (YC, 네이버 D2SF 등) |
| `list/feed.json` | `site/feed.json` | 뉴스 |
| `list/social.json` | `site/social.json` | 사용기 |
- 이 저장소를 fork·clone해 쓰고 있으면 원본 저장소의 `list/`만 가져온다:
  `git fetch upstream && git checkout upstream/main -- list/`
  (`upstream`은 원본 저장소. 없으면 `git remote add upstream <원본 저장소 주소>`.) 내 `site/`는 건드리지 않는다.

## 1. 할 일 고르기

```bash
python3 scripts/shared_list.py todo --out /tmp/todo.json
```

- 내 데이터(`site/data/papers-etc.json`, `site/feed.json`, `site/social.json`)에 같은 `url`이 없고, `skipped.json`에 기록하지 않은 것만 나온다. 그래서 목록을 다시 받아도 **새로 생긴 항목만** 나온다.
- 너무 오래된 것까지 나오면 `--since <YYYY-MM-DD>`로 자른다.
- 주제 태그는 목록에 없다. 내 관심사에 맞는지는 2장에서 원문을 보고 내 `site/config.json` 기준으로 판단한다.
- `th`(분류 코드)는 목록을 만든 사람의 탭 분류다. 내 config의 `tabs[].categories`가 같으면 그대로 쓰고, 다르면 다시 고른다.
- 한 번에 많아도 30건 안팎만 한다. 남은 것은 다음에 한다. 학회 논문 목록(TAP·CHI·SIGGRAPH)은 수백 건이라, 처음에는 내 관심사에 가까운 분류(`th`)부터 고른다.

## 2. 한 건씩 채우기

1. `url`을 연다. 열리지 않거나 내용이 목록 정보와 다르면(다른 글, 삭제됨) **넣지 않고** 보고 목록에 적는다.
2. 내 관심사(`site/config.json`)에 맞지 않으면 넣지 않는다. 목록에 있다고 다 넣지 않는다.
   넣지 않은 항목은 다음에 다시 나오지 않게 기록한다(열리지 않은 것은 기록하지 않는다. 나중에 열릴 수 있다):
   `python3 scripts/shared_list.py skip <url...> --reason "관심사 밖"`
3. 글을 쓴다. 규칙은 `write-summary` skill:
   - 논문: `hook`, `s`. `id`는 내 파일의 규칙대로 새로 붙인다.
   - 스타트업: `hook`(무엇을 만드는지 명사구), `s`(1~2문장: 무엇을 하는 팀인지, 창업 연도·위치·규모처럼 원문에 있는 사실). `img`는 `false`.
   - 뉴스·사용기: `title`, `pts`.
4. 목록의 사실 필드는 그대로 쓰되, 원문과 다르면 원문을 따른다(날짜, 학회명 등). 학회명은 확인된 경우만 쓴다.
5. `tg`는 내 config의 주제 id로 붙인다. 판단이 어려우면 빼 둔다(사이트가 핵심어로 붙인다).
6. 썸네일(`img`, `f`, `w`, `h`)은 손으로 쓰지 않는다. 3장에서 `epoche thumbs`가 채운다.

## 3. 넣고 확인

- 각 파일 맨 앞(최신이 위)에 넣고 기존 항목은 유지한다. 한 줄에 객체 하나 형식을 지킨다.
- JSON으로 읽히는지 확인한다: `python3 -c "import json;[json.load(open(f)) for f in ['site/data/papers-etc.json','site/feed.json','site/social.json']]"`
- 논문 썸네일을 만든다. 논문의 Figure 1을 `site/img/<arxiv>.jpg`로 저장하고 항목에 `img`, `f`, `w`, `h`를 채운다. 그림 파일은 `.gitignore`로 저장소에 안 올라간다.
  ```bash
  python3 epoche/epoche.py thumbs
  ```
  PyMuPDF가 없으면 arXiv HTML에 그림이 있는 논문만 된다(`python3 -m pip install pymupdf`). 명령을 실행할 수 없으면 건너뛰고 보고에 적는다.
- 보고: 파일별로 넣은 항목, 열리지 않아 뺀 항목, 관심사에 맞지 않아 뺀 항목 수, 썸네일을 만든 논문 수.
