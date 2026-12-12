---
name: topic-survey
description: Use when writing or updating a survey note (00-survey) that gathers the papers, benchmarks, and products of one topic. It builds a map of the topic by organizing a taxonomy table, reading order and progress status, a comparison of approaches, a product list, and sources.
---

# Topic survey (topic-survey)

Once paper notes pile up, the individual notes alone do not show "how this field divides up, what has been read, and what is missing". The survey note is a **map**, one per topic folder.

**Output language:** the survey note and the product list are written in Korean, following the templates below.

## 0. Location and scope

- `<papers>/<topic>/00-survey.md`. One per topic folder.
- Matching topics to `topics` in `site/config.json` makes it easy to move between the site and the vault (not required).
- Write the survey scope (conferences, years, whether products are included) at the top. Anything outside the scope is "범위 밖" ("out of scope"), not "찾지 못했다" ("not found").

## 1. Skeleton

```markdown
---
type: "survey"
title: "<주제> 서베이"
topic: "<주제 폴더 이름>"
date: "YYYY-MM-DD"
tags: ["survey"]
---
# <주제> 서베이
### <이 주제가 다루는 문제를 한 줄로>

**조사일: YYYY-MM-DD** · 범위: <학회·분야·제품 포함 여부>
정리된 노트: [[01-…|약칭]] · … · 데이터셋: [[데이터셋 목록]] · 제품: [[제품 목록]]

> [!abstract] 요약
> 4~6문장. 이 분야가 몇 갈래로 나뉘는지, 각 갈래의 대표 연구, 아직 없는 것.

**Key Questions**
1. …

---
## 1. 분류            ← 표: 유형 | 예측/처리 대상 | 시점·조건 | 대표 연구
## 2. 읽을 순서와 상태  ← 표: 순서 | 논문 | 유형 | 왜 읽나 | 상태
## 3. 비교            ← 이 주제에서 중요한 축 1~3개로 노트들을 비교
## 4. 공통 원칙과 빈 곳 ← 여러 논문에 반복되는 설계, 아무도 안 한 것
## 5. 제품·실사용      ← 있으면. 상세는 제품 목록 노트로
## 6. 출처
```

## 2. Rules per section

### Taxonomy (분류)
- Divide the branches by **what they do differently** (prediction target, input, intervention timing). Do not divide them by conference or year.
- If one work spans two branches, put it under the main one and note this in the remarks.

### Reading order and status (읽을 순서와 상태)
- Status is `done` (a summary note exists) · `deep` (a deep-reading note exists) · `대기` (waiting) · `제외(이유)` (excluded, with the reason).
- When a note is created, update this table first. This table is the progress board of the topic folder.

### Comparison (비교)
- Pick only the comparison axes that are actually used for judgment in this topic: e.g., "올바른 개입 시점의 정의" (definition of the right intervention timing), "계획이 바뀔 때 다시 세우는가" (does it replan when the plan changes), "학습 방식" (training method).
- Table format: `| 노트 | 축1 | 축2 | 근거 |`. In the evidence (근거) column, write the paper's section or table number.
- Do not leave a cell empty when the note has no evidence for it; write "보고 안 됨" ("not reported").

### Common principles and gaps (공통 원칙과 빈 곳)
- For a design that recurs across several notes, state how many papers it came from.
- Say "nobody has done this" only within the survey scope: "이번 조사 범위에서 찾지 못했다" ("not found within the scope of this survey").
- Put ideas for combining approaches last in this section, under a line `조합 아이디어:`. They are the survey writer's, so do not write them as findings of the papers.

## 3. Product list (optional)

If there are several products or startups, collect them in a single `<papers>/Products/제품 목록.md`.

```markdown
# 제품 목록

| 근거 수준 | 의미 |
|---|---|
| 독립 검증 | 제3자 연구나 감사가 공개됨 |
| 위탁 시험 | 회사가 의뢰한 외부 시험 (회사가 결과 발표) |
| 자체 발표 | 회사 홈페이지·보도자료의 수치만 있음 |
| 기능 설명 | 수치 없이 기능만 설명됨 |

## 1. 요약
| 제품 | 회사 | 도메인 | 센서 | 처리 대상 | 방식 | 근거 수준 | 관련 노트 |

## 2. 제품별
### <제품> (<회사>)
- 무엇을 하나 / 어떻게 / 공개된 수치(출처, 근거 수준) / 관련 노트
```

- Always label company-announced numbers as "회사 발표" ("company announcement"). Do not drop the evidence-level (근거 수준) column.

## 4. Updating

- When a new paper note comes into this topic: update the "정리된 노트:" line, the taxonomy table, the reading-order table, and the comparison table.
- Reflect the update date in the frontmatter `date`.
- When changing an existing survey, show the changes first and get confirmation.
