---
name: collect-papers
description: 오늘의 새 논문을 찾아 site/data/papers-etc.json에 넣을 때 쓴다. scripts/paper_candidates.py로 후보를 모으고, site/config.json의 주제·검색어·기준 논문으로 고른다.
---

# 논문 수집 (collect-papers)

매일(또는 주 1회) 새 논문을 찾아 사이트의 `site/data/papers-etc.json`에 넣는 규칙이다. 어떤 AI 에이전트가 해도 같은 결과가 나오게 쓴다. **무엇에 관심 있는지는 이 파일이 아니라 `site/config.json`에 있다.** 관심사가 바뀌면 설정만 고친다.

## 0. 입력과 출력

- 관심사: `site/config.json`
  - `collect.papers.queries`: arXiv 검색어 묶음 (`name`, `q`)
  - `collect.papers.seeds`: 기준 논문(arXiv 번호). 이 논문을 인용한 논문과 비슷한 논문을 따라간다. 이름에 핵심어가 없는 논문(예: StreamBridge, StreamDLM)은 이쪽으로 잡힌다
  - `collect.papers.days`: 며칠 전까지 볼지
  - `topics`: 관심 주제 P1~P8과 핵심어 (고를 때 기준)
  - `tabs[key=etc].categories`: 항목 분류 `th` (A~G)
- 출력: `site/data/papers-etc.json` 맨 앞에 새 항목 추가 (최대 `max_per_run`, 기본 8건)

## 1. 후보 모으기 (스크립트)

```bash
python3 scripts/paper_candidates.py --out /tmp/paper-candidates.json
```

- 이미 사이트에 있는 논문(arXiv 번호·제목)은 스크립트가 뺀다.
- `why`에 어디서 찾았는지가 있다. 여러 갈래에서 잡힌 논문(`why`가 2개 이상)이 대개 더 관련 있다.
- 처음 쓰거나 기준 논문을 새로 넣었으면 `--days 400`으로 한 번 넓게 훑는다.
- 네트워크 호스트: `export.arxiv.org`, `api.semanticscholar.org` (학회 확인에 `api2.openreview.net`, `api.openalex.org`)

## 2. 고르기 (AI)

후보의 제목과 초록을 읽고 고른다. 기준:

1. `topics` 중 하나 이상에 **직접** 해당한다. 핵심어가 겹치기만 하고 다른 분야면 뺀다(예: "streaming"이 영상 전송·압축 뜻, "world model"이 게임 엔진·자율주행 전용).
2. 방법·벤치마크·데이터셋·사용자 연구처럼 **가져다 쓸 게 있는** 논문을 우선한다.
3. 기준 논문과 같은 흐름(같은 문제를 다른 방법으로 푸는 논문, 그 논문을 평가하는 벤치마크)은 우선한다.
4. 같은 주에 비슷한 논문이 여럿이면 가장 대표적인 것 위주로, 나머지는 건수를 아낀다.
5. 기준 논문 자체가 사이트에 없으면 함께 넣는다.

애매하면 넣지 않는다. 고른 논문마다 왜 골랐는지 한 줄을 작업 보고에 남긴다.

## 3. 학회 확인 (스크립트)

> 자동 실행(`automation/collect.sh`)에서는 에이전트가 명령을 실행하지 않는다. 후보는 스크립트가 미리 뽑아 주고, `v`는 `"arXiv"`로 두면 스크립트가 새 논문의 학회를 확인해 고친다. 아래는 사람이 직접 돌릴 때의 방법이다.

```bash
python3 epoche/epoche.py venue "정식 영문 제목" "다른 제목" …
```

- `venue`가 나오면 그 학회와 연도를 쓴다(예: `NeurIPS 2025 poster` → `"NeurIPS 2025"`).
- 안 나오면 `"arXiv"`. 저자가 Comments에 "Accepted to …"라고만 쓴 경우도 `"arXiv"`로 둔다(확인된 것만 학회명).
- OpenReview의 "CoRR"는 arXiv라서 학회가 아니다.

## 4. 항목 쓰기 (AI)

기존 항목과 같은 형식이다.

```json
{
 "th": "F",
 "id": "e58",
 "d": "2026-11-28",
 "v": "arXiv",
 "t": "정식 영문 제목",
 "au": "첫 저자, 둘째 저자 외",
 "hook": "무엇을 하는지 한 구절 (한국어, 25자 안팎)",
 "s": "3~5문장 요약 (한국어, ~다 체, 300~450자)",
 "url": "https://arxiv.org/abs/2611.38688",
 "ag": false
}
```

- `th`: `tabs[key=etc].categories`에서 가장 맞는 하나.
- `id`: 파일 안에서 가장 큰 `eNN` 다음 번호.
- `d`: arXiv 첫 공개일(`published`).
- `au`: 저자 두 명 + "외". 두 명 이하면 모두.
- `ag`: 사용자를 대신해 스스로 계획하고 행동하는 에이전트를 다루면 `true`.
- `tg`, `img`, `f`, `w`, `h`는 쓰지 않는다. 주제 태그는 사이트가 `topics` 핵심어로 붙이고, 썸네일은 사람이 로컬에서 `python3 epoche/epoche.py thumbs`로 만든다(매일 자동 수집 중에는 만들지 않는다).

`hook`과 `s`는 **`skills/write-summary/SKILL.md`의 논문 규칙대로** 쓴다(기존 한계 → 방법 → 실험 설정 → 결과 → 단서, ~다 체, 초록 옮기지 않기, 수치는 비교 대상과 함께). 내기 전 그 파일 4장의 확인 목록을 한 번 거친다.

## 5. 저장과 확인

1. 새 항목을 `papers-etc.json` **맨 앞**에 넣는다(최신이 위).
2. JSON이 깨지지 않았는지, 같은 `url`이 두 번 들어가지 않았는지 확인한다.
   ```bash
   python3 -c "import json;L=json.load(open('site/data/papers-etc.json'));u=[d['url'] for d in L];assert len(u)==len(set(u));print(len(L))"
   ```
3. 커밋 메시지: `papers: 새 논문 N건 (YYYY-MM-DD)`. 이 파일 말고는 건드리지 않는다. 자동 실행(`automation/collect.sh`)에서는 커밋·푸시를 스크립트가 하니 하지 않는다.

## 6. 하지 않는 것

- 피규어·PDF를 저장소에 올리지 않는다(라이선스가 논문마다 다르다).
- 초록·본문을 길게 옮기지 않는다.
- 확인 안 된 학회명을 `v`에 쓰지 않는다.
- 관심사(검색어·기준 논문)를 이 파일에 적지 않는다. `site/config.json`에 적는다.
