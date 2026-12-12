---
name: paper-note
description: Use when filling a paper note in the inbox (a note created by epoche add or by the site's "받은함에 담기" button) into a readable summary note. Fills the one-liner, summary, key-facts table, datasets, and relations to other notes. More detailed than the site's short summary, lighter than deep-note.
---

# Paper summary note (paper-note)

Paper notes have three levels. This skill is the middle one.

| Level | Where | Length | skill |
|---|---|---|---|
| Short summary | Site (`papers-etc.json`) | 3–5 sentences | `write-summary` |
| **Summary note** | Vault inbox note | About one and a half screens | **`paper-note`** |
| Deep reading | Vault topic folder | Section-by-section commentary, figures, source quotes | `deep-note` |

The goal is that the reader can tell "what, how, evaluated on what, how well, and what it connects to" without reopening the paper.

Write the note itself in Korean (평서문, ~다 체), following `write-summary`.

## 0. Input and output

- Input: one inbox note (`<papers>/<arxiv>.md`, with `arxiv`, `title`, `url` in the frontmatter). `<papers>` is `vault`/`papers_folder` in `epoche/epoche.toml`.
- **Read [example.md](example.md) first.** Match its length, style, and how fully it fills the table cells.
  - In your report, write down how many concrete values (numbers, model names, data scale) each cell of the example's "핵심 정리" table contains, and compare your note's cells by the same standard. Refill any cell that has fewer values than the example.
- Source: do not open the web directly; get a local copy first.
  ```bash
  python3 epoche/epoche.py fetch <arxiv>     # writes text.md, figures.md, status.json to sources/<arxiv>/
  ```
  If `text` in `status.json` is `html` or `pdf`, **read `text.md` from start to finish** before writing (do not write from the abstract alone). Experimental setup, result numbers, and limitations are in the later part of the text (Evaluation, Discussion, Conclusion).
  If you cannot run the command or `text` is `none`, open `https://arxiv.org/html/<id>`. If you still cannot read the full text, write only what is in the abstract and add "본문 미확인" at the end of the summary.
- Output: the empty sections and frontmatter fields of the same note. Do not create a new note.
- Do not touch sections a person already wrote (`summary_by: me`, `## 내 메모`).

## 1. What to fill

### Frontmatter

| Field | How to fill |
|---|---|
| `hook` | The hook rule from `write-summary` (noun phrase of about 25 characters) |
| `datasets` | Datasets used or built **that have a dataset note** (including ones created this time). `["[[EgoExo4D]]", "[[COIN]]"]`. Decide whether to create a note using chapter 1 of `dataset-note`; datasets without a note go only in the body's "데이터셋" section |
| `builds_on` | Methods this paper directly extends or takes over as-is **that have a note in the vault** |
| `compares_with` | Methods compared as baselines in the experiments that have a note in the vault |
| `related` | Vault notes that solve the same problem in a different way (the paper does not need to cite them) |
| `topic` | Name of the vault's topic folder. If already set, leave it. If empty, pick a matching topic that has a survey; if none, leave it empty and say so in the report |
| `themes` | List of `id`s of the `topics` in `site/config.json` that it touches: `["P1", "P2"]`. Keep consistent with the body's "왜 볼 만한가" |
| `status` | `read` once everything is filled |
| `summary_by` | `ai` |

Relation fields follow the definitions in the `link-notes` skill. Papers that have no note in the vault do not go in relation fields; write them only by name and link in the body's "관계" section.

### Body

```markdown
## 한 줄
<hook을 한 문장으로 풀어 쓴 것. 무엇을 하는 시스템/모델/데이터셋인지>

## 요약
<5~8문장, 450~700자. write-summary의 논문 순서(기존 한계 → 방법 → 실험 설정 → 결과 → 단서)를 따르되,
방법을 두세 문장으로 늘려 입력·출력·핵심 구성 요소가 보이게 쓴다.>

## 핵심 정리

| 항목 | 내용 |
|---|---|
| 문제 | 무엇이 안 됐나 (한 줄) |
| 입력 → 출력 | 예: 1인칭 영상 스트림 → 개입 시점과 발화 |
| 방법 | 핵심 구성 요소 2~4개 |
| 학습 | 데이터, 지도 방식, 규모 (없으면 "학습 없음") |
| 평가 | 벤치마크·지표·비교 대상 |
| 주요 결과 | 수치 1~3개, 비교 대상과 함께. 정답을 입력으로 받는 oracle·상한 행이 더 높으면 그 사실도 적는다 |
| 공개 | 코드·데이터·모델 공개 여부 (확인한 링크) |
| 한계 | 저자가 밝힌 것 1~2개. 한계 절이 없으면 "저자가 밝힌 한계 절 없음"이라고 쓴다. 작성자가 본 것은 "저자가 밝히지 않았지만 …"처럼 문장으로 구분한다 |

## 데이터셋
- [[EgoExo4D]]: 평가 (keystep 인식)
- 자체 수집: 영상 324개, 공개 여부 미기재

## 관계
- 확장: [[...]] — 무엇을 가져와 무엇을 바꿨나
- 비교: [[...]] — 어떤 실험에서 몇 대 몇
- 같은 문제: [[...]] — 무엇이 같고 다른가

## 왜 볼 만한가
<site/config.json의 topics 중 어디에 닿는지 1~3줄>
```

## 2. Writing rules

- Count the summary length to fit it: check with something like `python3 -c "import sys;print(len(sys.stdin.read().strip()))" < 요약.txt`.

- Tone, number formatting, and marking who made a claim follow `write-summary`. Do not copy or directly translate abstract sentences.
- Keep technical terms in English (world model, plan state, false positive).
- Write numbers in the table exactly as they appear in the paper's tables and text. Do not round or compute to create new numbers. If you did compute one, add "(계산)".
- If the "주요 결과" cell would hold more than 3 comparisons, put a `### 주요 결과 (Table N, p. N)` table below the key-facts table and copy over the source results table. The rules for not dropping rows or columns and writing numbers as-is follow chapter 4 of `deep-note`, "원문 표 옮기기" (copying source tables).
- Write concrete values in cells. Do not write cells that contain only "향상", "우수", "좋음" (`epoche check` gives a WARN).
- Separate what the paper says from the note writer's interpretation **by where it is written**, and do not tag individual sentences. The summary and the key-facts table contain only what the paper says. The writer's own reading goes in "관계" and "왜 볼 만한가", which are the writer's by nature and need no mark. In the "한계" row, set the writer's observation apart in the sentence ("저자가 밝히지 않았지만 …").
- Write a venue name only when `venue_verified: true`. Otherwise leave it as arXiv.

## 3. Check

```bash
python3 epoche/epoche.py check <노트 경로>
```

Fix until ERROR is 0. Review each WARN and keep it if there is a reason. The check looks only at format, length, and banned expressions. Check the content yourself against the list below.

- [ ] The summary has the existing limitation, the order in which the method works, the experimental setup (data, scale, baselines), and the result numbers
- [ ] The numbers in the table actually appear in `text.md`
- [ ] If you copied a results table, it has the same number of rows and columns as the source table (anything dropped is noted below the table)
- [ ] The summary and the key-facts table hold only what the paper says; the writer's reading is only in "관계", "왜 볼 만한가", and a clearly worded part of the "한계" row

Agents that cannot run commands check against the list above and the list in chapter 4 of `write-summary` instead.

## 4. After finishing

1. If a new dataset came up, update the dataset notes and index with the `dataset-note` skill.
2. Update related notes following the list in section 2 "Updating together" of the `link-notes` skill.
3. When changing **existing** notes in the vault, show the changes first and get confirmation. Report newly created files as a list.
