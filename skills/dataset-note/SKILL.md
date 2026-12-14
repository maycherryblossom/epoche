---
name: dataset-note
description: Use when organizing the datasets and benchmarks that appear in paper notes into the vault's dataset index and dataset notes. Covers creating a new dataset note, adding a row to the index, updating the table of which notes use a dataset, and writing a note that compares several datasets against the same criteria.
---

# Dataset notes (dataset-note)

**Output language: the notes, the index, and the comparison notes are written in Korean. Section titles and fixed phrases in the templates below are used exactly as written.**

When the same dataset appears in several papers, do not describe it differently in each paper. Collect it in **one dataset note**. Paper notes only link to that note. This way both "which papers used this dataset?" and "what was this paper evaluated on?" can be answered from either side.

## 0. Location

```
<papers>/Datasets/
  데이터셋 목록.md            ← 전체 목록 (하나)
  <주제> 데이터셋 비교.md      ← 필요할 때만
  pdf/, figures/              ← 정독 노트의 원문과 그림
  <분류>/<데이터셋 이름>.md     ← 주요 데이터셋마다 하나
```

(The tree above: `데이터셋 목록.md` is the single full index and `<주제> 데이터셋 비교.md` comparison notes stay at the top. Each dataset note lives one level down in a category folder `<분류>/`.)

- Category folders in use: `1인칭 영상`, `물체 상태 변화`, `절차·웹 영상`, `Proactive·실수`, `사전학습·기타`. Put a new dataset note in the closest one. Make a new category only when none fits and at least three notes would go in it; say so in the report.
- Inside a dataset note, relative links are one level deeper: a paper note is `../../<topic>/NN-이름.md`, and the shared folders are `../figures/…` and `../pdf/…`. Wikilinks (`[[이름]]`) resolve by file name and need no change when a note moves.

- `<papers>` is `vault`/`papers_folder` in `epoche/epoche.toml`. You may rename the folder to fit your vault, but use one name within a vault.
- File names use the dataset's **official spelling**: `EPIC-KITCHENS-100`, `Something-Something v2`, `Ego4D`. Wikilinks resolve by file name, so once a spelling is chosen, do not change it. Put other spellings (SSv2, EK-100) in the note's frontmatter `aliases`.

## 1. Deciding whether to make a separate note

| Case | What to do |
|---|---|
| Used by 2 or more notes in the vault | Make a dataset note |
| A dataset **built by** a paper in the vault | Make a note even if only 1 paper uses it. Link the building paper's note in the "구축 논문" (building paper) row |
| A dataset used as the **source** (원천) of a dataset note in the vault (re-annotated or subselected from it) | Make a note. Link the two notes to each other |
| A benchmark used once for evaluation by only 1 paper | No note; one row in the index only |
| The paper's own collected data (no name) | No note or index row; in the paper note, give only the size and whether it is public |

## 2. Dataset note

This is the short note format. For in-depth notes covering label units and measurement scope, annotation file structure, and self-counted statistics, follow the `dataset-deep-note` skill.

```markdown
---
type: "dataset"
aliases: ["SSv2"]
tags: ["dataset"]
---
# Something-Something v2

<한 줄: 무엇을 담은 데이터셋인지. 구축 논문이 볼트에 있으면 "[[노트|이름]] 논문에서 구축했다.">

| 항목 | 내용 |
|---|---|
| 구축 논문 | [[노트\|이름]] · 1저자 et al., 연도 (볼트에 없으면 arXiv/DOI 링크) |
| 유형 | 예: 1인칭 절차 영상, 행동 구간 주석 |
| 규모 | 시간·클립 수·주석 수 등 원문 수치 |
| 주석 | 무엇이 라벨링되어 있나 |
| 수집 방식 | 촬영 장비·환경, 연출 여부, 자동/사람 주석 |
| 공개 | 링크, 라이선스, 신청 필요 여부 |

## 특징

- 이 데이터셋으로 무엇을 할 수 있고 무엇을 할 수 없는지 3~6줄.
- 규모·분포 수치는 원문 그대로, 출처가 다른 수치는 출처를 적는다.
- 직접 데이터를 열어 확인한 내용이면 "(직접 확인: 파일/방법)"을 붙인다.

## 노트에서의 사용

| 노트 | 용도 | 내용 |
|---|---|---|
| [[노트\|약칭]] | 구축 / 원천 / 사전학습 / 학습 / 평가 / 방법 차용 | 어느 실험에서 어떻게 썼나 한 줄 |

← [[데이터셋 목록]]
```

- The **용도** (usage) column of the "노트에서의 사용" table takes one of: 구축 / 원천 / 사전학습 / 학습 / 평가 / 방법 차용 (built / source / pretraining / training / evaluation / method borrowed). If one note uses the dataset for two purposes, do not split the row; write "학습·평가".
- Do not download the raw dataset (videos, images). Even when opening annotation files, tell the person the size and source and get confirmation before downloading. (Exception: the public text annotation files in chapter 3 of `dataset-deep-note`.)

## 3. Dataset index

```markdown
# 데이터셋 목록

<어떤 노트들의 데이터셋을 모았는지 한 줄>

노트 약칭: **ABC** = [[01-abc|ABC]] · **XYZ** = [[02-xyz|XYZ]]

## 1. 볼트의 논문이 구축한 데이터셋
| 데이터셋 | 구축 논문 | 유형 | 규모 | 특징 | 사용 노트 |

## 2. 학습·사전학습·원천 데이터
| 데이터셋 | 유형 | 규모 | 특징 | 사용 노트 |

## 3. 평가 벤치마크
### 3.1 <분야>
| 데이터셋 | 유형 | 규모 | 특징 | 사용 노트 |
```

- Link a dataset's name only if it has a note.
- The "사용 노트" (using notes) cell holds the abbreviation and usage: `ABC (학습·평가), XYZ (평가)`.
- Split into field groups (3.1, 3.2 …) when there are more than 5 datasets.

## 4. Dataset comparison note

Make one only when comparing several datasets on the same criteria to answer a specific question (e.g. "계획에서 크게 벗어난 사례가 있는 데이터셋은?", "which datasets contain cases that deviate far from the plan?").

```markdown
# <주제> 데이터셋 비교

<무엇을 찾으려고 비교하는지 한 줄>
**조사일: YYYY-MM-DD** · 관련 노트: [[...]]

> [!abstract] 요약
> 결론 3~5문장. 찾지 못한 것도 "확인하지 못했다"로 쓴다.

## 1. 비교 기준        ← 기준을 먼저 정의 (표: 수준 | 정의 | 예)
## 2. 데이터셋 비교     ← 표: 데이터셋 | 기준1 | 기준2 | … | 근거
## 3~. 데이터셋별 확인  ← 직접 열어 본 결과, 수치, 사례
## N. 출처
```

- Give evidence for each criterion: the paper's table number, the annotation file, a self-counted number.
- For self-counted numbers, also write how they were counted (file, conditions).

## 5. What to update together (checklist)

When a dataset appears in a new paper note:

- [ ] All of them in the "데이터셋" section of the paper note body; in the frontmatter `datasets`, only those that have a note
- [ ] If a dataset note exists, one row in its "노트에서의 사용" table
- [ ] If there is no note and the dataset meets the criteria in chapter 1, a new note
- [ ] In the dataset index, add a row or update the "사용 노트" cell, and add the new note to the abbreviation line

When changing an existing note, first show what will change and get confirmation. Report newly created files as a list.
