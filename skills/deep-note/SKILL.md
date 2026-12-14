---
name: deep-note
description: Use when writing a deep Obsidian commentary note on one paper (section-by-section commentary, tables, figures, source quotes, limitations, relations to other notes).
---

# Deep-reading note style guide (deep-note)

These are the rules for writing a detailed commentary note on a paper whose status was changed to `status: deep`. If a summary of about one and a half screens is enough, use `paper-note`. When your vault has a reference note, write its path here; when the format changes, edit only this file.

Write the note itself in Korean (평서문, ~다 체), as chapter 3 requires. Source quotes stay in the original English (chapter 6).

## 0. Input and output

- **Read [example.md](example.md) to the end first.** It is a real note with only the source quote blocks removed. Match its section structure, how much it uses tables, and its style.
  - Before writing, put the example's **list of tables** in your report: one line each, `절 · 표가 다루는 것 · 열 제목` (section · what the table covers · column titles). The example has more than 10 tables.
  - After writing, put your note's list of tables in the same format side by side, and if any kind of table in the example (comparison table, component table, training-stage table, results table, limitations table) is missing, give the reason.
  - If the two lists are not in the report, the work is not finished.
- Input: arXiv ID (or PDF), and the frontmatter of the inbox note (`_inbox/<arxiv>.md`) if there is one
- Getting the source: `uv run --with pymupdf python3 epoche/epoche.py fetch <arxiv>` → creates the text (`text.md`), figures (`fig-NN.png`), figure list (`figures.md`), and PDF (`paper.pdf`) in `sources/<arxiv>/`. **Always run it with PyMuPDF** (`uv run --with pymupdf`, or `python3 -m pip install pymupdf` first). Plain `python3` usually lacks it, and then fetch downloads neither the PDF nor its figures. The last log line reads `그림 N/M`; if N is smaller than M or there is no `paper.pdf`, fix this before writing. **Read `text.md` to the end before writing.**
- Output: `<papers>/<topic>/NN-<짧은-이름>.md` (`<papers>` is `vault`/`papers_folder` in `epoche/epoche.toml`)
  - `NN` is the sequence number within the topic folder (starting at 01). The survey is `00-survey.md`
  - The PDF goes to `<papers>/<topic>/pdf/NN-<이름>.pdf`, figures to `<papers>/<topic>/figures/NN-<이름>/fig-NN.webp`
  - The PDF file name must be unique within the vault (source links find the PDF by file name)
- If there is an inbox note, put `[[NN-이름]]` in its `deep:` and set its `status` to `deep`. When the deep note is finished, set `status` to `done` in both the inbox note and the deep note

## 1. Frontmatter

Use the same field names as the inbox note. In the detailed note, keep only the fields below.

```yaml
---
type: "paper"
arxiv: "2605.24526"
title: "정식 영문 제목"
published: "2026-05-23"
venue: "arXiv"            # venue name only if confirmed (e.g. "UIST 2024", "IMWUT 2026")
venue_verified: false
venue_source: ""          # doi:… · openreview · openalex · CVF open access
venue_claimed: ""         # stated by the authors or an external record, but not confirmed
license: "CC BY 4.0"
url: "https://arxiv.org/abs/2605.24526"
topic: "주제 폴더 이름"
themes: []
builds_on: []            # relation fields: see the link-notes skill
compares_with: []
related: []
datasets: []
status: "done"
rating:
tags: ["paper"]
---
```

- Write a venue name in `venue` only if it is confirmed by a DOI, an OpenReview acceptance record, or the venue's published version (CVF, etc.). If there is only an arXiv Comments field or OpenAlex, write it in `venue_claimed`.
- "CoRR" on OpenReview means arXiv (DBLP notation), so it is not a venue.

## 2. Document skeleton

Keep this order. Change the content of section titles to fit the paper.

```markdown
# 짧은 이름
### 무엇을 하는 시스템/모델/벤치마크인지 한 줄 (명사구)

**저자(3~7명, 많으면 "et al.") · 소속 · 학회 또는 arXiv 번호v (YYYY-MM, 분야)** ([DOI …](https://doi.org/…))
[원문 PDF](https://arxiv.org/pdf/<id>v<n>) · [arXiv](https://arxiv.org/abs/<id>) · [HTML]/[코드·데이터](…)
데이터셋: [[데이터셋 노트]] · … · [[데이터셋 목록|전체 목록]]

> [!abstract] 요약
> 4~6문장. 기존 방식의 한계 → 제안 → 핵심 수치 → 해석 한 문장.

**Key Questions**
1. …
2. …
3. …

---

## 1. 문제 정의: <한 구절>
## 2. 기여
## 3. 방법 / 구조 (§N)
## 4. 평가 / 결과 (§N)
## 5. 설계 논의 (§N)        ← only if the paper has it
## N. 한계와 검토 사항
### 다른 노트와의 관계        ← subsection under the limitations section
## N+1. 관련 개념의 출처 (또는 관련 연구)
## 부록: 원문 부록 그림        ← only if the paper has appendix figures
## 부록: 그림·표 목록
```

- Put `---` between major sections.
- Append the paper's section number in parentheses at the end of a section title: `## 3. 방법: Track-Forecast-Act (§3)`, `### 4.2 주요 결과 (Table 1)`.
- If figure and table numbers differ between versions, state in one line below the summary which version the numbering follows: `*그림·표 번호는 arXiv v1 PDF 기준이다.*`

## 3. Style

- Korean declarative sentences (~다 체). One point per sentence.
- Keep technical terms in English: plan state, input context, controlled comparison, representation collapse, selective decoding, sparse annotation → dense supervision.
- Do not use casual expressions or ones that read as AI-written: "골라 쓴다", "읽는 법", "주목하자", "핵심이다", "~해 보자", "살펴보자". `epoche check` checks this list.
- Every sentence must carry one piece of information. Delete empty sentences such as "이는 중요한 의미를 가진다", "다양한 실험을 통해".
- Do not use analogies of your own. Do not use emphasis callouts such as 💡 either.
- **Do not translate the paper's metaphors literally into Korean and use them as the subject.** Even if the source writes "the clock scores", do not render it as "시계가 점수를 얻는다". Write what is input, which judging rule causes it, and what number results. If the metaphor is needed, keep the original English in quotes.

| 모호한 표현 | 고친 표현 |
|---|---|
| 시계가 점수를 얻는다 | 첫 확인만 ±15초 안에 들면 인정되므로, 경과 시간만 보고 말할 시점을 고르는 규칙도 점수를 받는다 |
| 영상을 보지 않는 시계 | 프레임을 입력으로 쓰지 않고 "시작 25초에 경보, 30초에 완료 확인"만 하는 규칙 |
| 모델이 시계를 따라간다 | time stamp만 2배·절반으로 바꿔도 실수 판별 AUROC가 0.971에서 0.79–0.80으로 떨어진다 |
| 쌍이 통제하는 것 | 같은 녹화의 같은 경과 시간에서 뽑으므로 주방, 사람, 카메라, 입력 창 길이가 같다. instruction은 다를 수 있다 |

- A paragraph that answers a question states the conclusion first, then gives the evidence in this order: "which design causes it → which experiment shows it (numbers) → how far it holds".
- Separate what the paper says from the note writer's interpretation **by where it is written**, and do not tag individual sentences. Sections that explain the paper contain only what the paper says. The writer's interpretation goes in the limitations table (chapter 8) and in "다른 노트와의 관계". If an interpretation cannot be avoided elsewhere, make it visible in the sentence itself ("…로 보인다", "…로 읽힌다") and never write it as the paper's claim. Write the authors' interpretation as "저자들은 …라고 해석한다".
- Use emphasis (`**…**`) only on words where the contrast is the point: "실수가 일어난 **뒤에**", "**시점**에서 나온다".
- Write numbers exactly as in the source, with units and comparison targets: "성공률을 15%에서 65%로 높였다".

## 4. Tables

- Write comparisons, components, conditions, metrics, results, and limitations as tables.
- Write column titles as precise nouns: "예측 대상", "주요 내용", "평가 항목", "구성 요소", "방법", "출력". Do not use question forms ("무엇을 맞히나").
- In results tables, bold the proposed method's row and mark metric direction with `↑`/`↓`.
- For experimental design, write a "조건" (conditions) table and a "지표 | 정의" (metric | definition) table separately.

### 원문 표 옮기기 (copying source tables)

- Copy the paper's results tables (Table N) into the note as tables too. **Do not drop rows (compared models, settings) or columns (metrics, datasets)**, and write numbers, units, and decimal places exactly as in the source. Do not pick only the best row or keep only the average.
- Keep bold in the note for best values the source bolded. Append metric direction to column titles with `↑`/`↓`.
- Append the source number and page to the table title: `### 6.1 분류와 검색 (Table 1, p. 6)`.
- If there are more than 8 columns, split the table by column groups (e.g. datasets 1–4 / 5–8). If it still has to be cut down, note what was dropped right below the table, as in `생략: 데이터셋별 8열 (원문 Table 1)`.
- List every table not copied into the body (including appendix tables) in "부록: 그림·표 목록" as `| Table N (p. N) | 주요 내용 |`. `epoche check` gives a WARN if a Table number that appears in the source `text.md` is missing from the note.
- Write concrete values in cells: numbers, model names and sizes, data scale, settings. Do not write cells that contain only "향상", "우수", "좋음", "높음" (`epoche check` gives a WARN).
- Before a table, write one sentence on what it compares against what; after it, write one or two sentences on the result as read from the numbers ("같은 ViT-L끼리 비교하면 10초 예측에서 7.1 → 11.7").

Bad example (picks rows, uses words instead of numbers):

```markdown
| 방법 | 결과 |
|---|---|
| 제안 방법 | 기존보다 향상 |
```

Good example (source rows and columns as-is, with source and direction marked):

```markdown
### 6.4 행동 예측 (Table 4, p. 8)

EPIC-KITCHENS-100 action anticipation. 지표는 Recall@5 ↑, 열은 예측 간격이다.

| 모델 | 1초 ↑ | 2초 ↑ | 4초 ↑ | 10초 ↑ |
|---|---:|---:|---:|---:|
| V-JEPA 2 ViT-g/384 | **39.7** | **28.6** | 19.3 | 8.2 |
| V-JEPA 2 ViT-L/256 | 32.7 | 23.4 | 15.9 | 7.1 |
| VL-JEPA ViT-L/256 | 34.2 | 26.0 | **19.4** | **11.7** |
```

## 5. Figures

```markdown
![Fig. 3 · 전체 구조](figures/01-abc/fig-03.webp)

*Fig. 3 · 그림이 보여 주는 흐름을 한두 문장으로. (A)(B) 패널은 차례로 설명. [원문 p. 4](https://arxiv.org/pdf/<id>v<n>#page=4)*
```

- **Put every figure of the paper in the note**, not a selection. A reader should not have to open the paper to see any figure.
  - Main-text figures go in the body, right after the paragraph that explains their content. Follow the note's flow, not the paper's order.
  - Figures from the paper's appendix (supplementary material) go in the section `## 부록: 원문 부록 그림`, placed just before `## 부록: 그림·표 목록`, in the paper's order. Each gets a one-sentence caption that says what it shows and what to look at, plus the page link. Several figures of the same kind (e.g. five training-sequence examples) may share one caption written under the last of them. An appendix figure that the body discusses (e.g. a result plot the body cites) goes in the body instead, and the appendix section says so in one line.
  - Failure cases the paper shows are never skipped: they are the only evidence of where the method breaks.
  - The alt text of every figure starts with its number (`![Fig. 3 · …]`, `![Fig. A2 · …]`). `epoche check` compares these numbers with the `Fig.` rows of the figure list and gives an ERROR for any figure that is listed but not shown, and, when `sources/<arxiv>/figures.md` exists, for any figure of the paper that the note does not show. List every figure on its own row or as a range (`Fig. 9–13`, `Figs. 3–5`).
- The caption is not a translation of the source caption; rewrite it with what is needed to read the figure.
- Use the figures `epoche fetch` cropped into `sources/<arxiv>/fig-NN.png`. Copy the figures you put in the note to `figures/NN-<이름>/` (convert to webp if you can).
- **Open each figure file before copying it.** The crop positions are set automatically and can be wrong (only one panel cropped, the table above cropped along with it). If wrong, view the whole page using the page number in `figures.md`, then crop again.
  ```bash
  uv run --with pymupdf python3 epoche/epoche.py crop sources/<arxiv>/paper.pdf 4 /tmp/p4.png --zoom 1          # view the whole page
  uv run --with pymupdf python3 epoche/epoche.py crop sources/<arxiv>/paper.pdf 4 fig-03.png 0.08 0.10 0.92 0.45  # x0 y0 x1 y1 (as 0–1 fractions)
  ```
- Agents that cannot view images check the content using the source captions in `figures.md` and write "그림 자르기 미확인" (figure crop unverified) in the report.
- A missing PyMuPDF is never a reason to leave figures out: run fetch again with PyMuPDF. A note whose appendix lists `Fig.` rows but whose body has no figure fails `check`. Write '그림 없음' only when the paper itself has no figures.
- Keep figures only in your vault; do not upload them to the public repository.
- In the appendix "그림·표 목록", list every figure and table as `| Fig. N (p. N) | 주요 내용 |` and `| Table N (p. N) | 주요 내용 |`.

## 6. Source blocks

For each commentary paragraph, attach the source sentences that support it as a collapsed quote block.

```markdown
> [!quote]- 원문 [[01-abc.pdf#page=4|§3.2 · p.4]]
> We formulate this as a conditional motion forecasting problem: …
>
> 두 번째 인용 문장 … [[01-abc.pdf#page=5|↗ §3.3 · p.5]]
```

- If there is a tool that computes the position inside the PDF (`selection=`), use it. If not, a `#page=N` link alone is fine. Either way, take the source sentences verbatim from the PDF and do not invent them.
- Keep quotes in the original English. Do not translate them.
- 1–3 sentences per block. Choose sentences that support a claim, definition, or number.
- Do not modify source blocks that are already in place.

## 7. callout

Use only the allowed ones.

| callout | Purpose |
|---|---|
| `> [!abstract] 요약` | The single summary at the very top of the document |
| `> [!quote]- 원문 …` | Source block (inserted by the tool) |
| `> [!warning] <제목>` | Numeric inconsistencies between text, figures, and tables; version differences |
| `> [!note] <제목>` | Facts outside the main flow, such as caveats the authors added or practical constraints |

## 8. Limitations and points to check

- Write it as a `| 한계 | 설명 |` table. 5–8 rows.
- Include both limitations the authors stated and ones the note writer found. Say when a limitation was stated by the authors, and attach a source block. Rows without that are the note writer's.
- Check the scope of generalization (tasks, sensors, viewpoints), rule-based vs. learned, data scale, and unreported numbers.

### 다른 노트와의 관계 (relations to other notes)

- For each note put in the frontmatter relation fields (`builds_on`, `compares_with`, `related`), explain it here in one line. The meaning of the fields follows the `link-notes` skill.
- Compare with other paper notes in the same vault. Use relative path links: `[XYZ](../Other%20Topic/02-xyz.md)`.
- Write what is the same and what differs (temporal resolution, prediction target, intervention timing), and write possible combinations last. This subsection is the note writer's comparison, so it needs no mark.

## 9. Sources of related concepts

- Format: `- **개념**: 한 줄 설명. [저자 연도](링크)`. Use DOI or arXiv links.

## 10. Dataset links

- Link datasets the paper uses or builds to dataset notes as the `dataset-note` skill describes, and update the index. Also put them in the frontmatter `datasets`.
- For self-collected data, write the scale and release status instead of a link: `데이터: 자체 수집(… 324개, 공개 여부 미기재)`.

## 11. Writing order

1. Get the source with `epoche fetch`. Copy `paper.pdf` to `pdf/NN-<이름>.pdf`, and read `text.md` to the end. Write the frontmatter and the head (title through Key Questions).
2. Write the section-by-section commentary. Decide where tables and figures go.
3. Check the figures (chapter 5) and insert them.
4. Insert source blocks, and check again that the quoted sentences actually appear in the PDF.
5. Write the limitations, relations to other notes, sources of related concepts, and the figure and table list.
6. Compare each Table in the source against the note one by one. For copied tables, check that the number of rows and columns matches the source; for tables not copied, check that they are in the figure and table list.
7. Fix until `python3 epoche/epoche.py check <노트>` finishes without ERROR, and review table WARNs one by one.
8. Update the inbox note's `status` and `deep`, and follow section 2 "Updating together" in the `link-notes` skill.

## 12. What not to do

- Do not put internal company material or company-perspective evaluations or hypotheses in the note.
- Do not copy the abstract as-is to use as the summary. Rewrite it.
- When changing an existing note, show the changes first and keep them reversible.

## Adapting to your vault

- Write the vault location and papers folder in `epoche/epoche.toml` (`vault`, `papers_folder`). This file is not committed to git.
- Edit `epoche/templates/paper.md` to fit your note format.
