---
name: dataset-deep-note
description: Use when writing an in-depth Obsidian note on a single dataset (label units and measurement scope, annotation file structure, self-counted statistics, lineage, viewpoint and domain, access and preservation, examples, uses). Also use when expanding a short dataset note, or when counting a public annotation file yourself to check it against the paper's numbers.
---

# Dataset deep-reading note (dataset-deep-note)

**Output language: the note is written in Korean. Section titles keep the Korean wording of the skeleton (a subtitle or a §/Table reference may be appended, as in example.md; section 5 takes the category name). Fixed phrases are used exactly as written.**

Use this when the short note from `dataset-note` (one-line description, info table, characteristics, usage table) is not enough. Where a paper deep note (`deep-note`) answers "what did this paper do?", a dataset deep note answers **"what can be measured with this data, what do the actual files look like, and what is needed to get and use it?"**

## 0. Input and output

- **First read [example.md](example.md) to the end.** It is a real dataset note with only the source-quote blocks removed. Match its section layout and table density.
- For writing style, tables, figures, source blocks, and callouts, follow chapters 3–7 of the `deep-note` skill as they are. This file lists only what **differs** for a dataset note.
- Input: the dataset name. Find the arXiv number of the building paper and fetch it with `uv run --with pymupdf python3 epoche/epoche.py fetch <arxiv>` (PyMuPDF is required for the PDF and its figures). If the vault already has a deep note for the building paper, reuse that note and its PDF and figures (do not fetch them again).
- Output: `<papers>/Datasets/<분류>/<공식 표기>.md` (category folder as in `dataset-note` section 0) (`<공식 표기>` = official spelling). If a short note already exists, expand the same file (show the changes and back it up before changing it).
- Pick only figures and PDF pages that show the dataset (example scenes, annotation interface, statistics), and open each one before including it.
  - If a deep note for the building paper **exists** in the vault: link the figures and PDF that note already cropped, by relative path. `![…](../../<topic>/figures/NN-이름/fig-03.png)`; source blocks use `[[NN-이름.pdf#page=N|…]]`.
  - **If not**: put the PDF at `<papers>/Datasets/pdf/<공식 표기>.pdf` and figures at `<papers>/Datasets/figures/<공식 표기>/fig-NN.png` (from the note: `../figures/<공식 표기>/fig-NN.png`). Source blocks use `[[<공식 표기>.pdf#page=N|…]]`.

## 1. Frontmatter

```yaml
---
type: "dataset"
aliases: ["HTC"]
tags: ["dataset"]
---
```

The note does not use the paper note's `arxiv` field, so `epoche check` does not run its source Table-number cross-check. Instead, check the appendix table list against the source yourself (chapter 5).

## 2. Document skeleton

The sections below are **all required**. If there is no content for a section, do not delete it; write "원문·저장소에 기술 없음" (not described in the source or repository).

```markdown
# <공식 표기>
### 무엇을 담은 데이터셋인지 한 줄 (명사구)

**저자 · 소속 · 구축 논문 [[NN-이름|약칭]] · 학회 (arXiv …)** ([DOI …](…))
[원문 PDF](…) · [arXiv](…) · [GitHub/다운로드](…) · [프로젝트 페이지](…)
데이터셋: [[원천]] (원천) · [[비교 대상]] (비교) · [[파생]] (파생) · [[데이터셋 목록|전체 목록]]

> [!abstract] 요약
> 4~6문장. 기존 데이터의 빈틈 → 이 데이터의 라벨 단위와 규모 → 직접 확인한 핵심 수치 → 쓸 때 주의할 점 한 문장.

*수치 기준 한 줄: 논문 판본, "직접 확인" 수치를 센 날짜와 파일.*

**Key Questions**  (3~4개, 데이터를 쓰려는 사람이 묻는 질문)

---
## 1. 데이터셋 정의 (§N)
### 1.1 기본 정보          ← 표 (2.1)
### 1.2 라벨 정의          ← 라벨 단위 하나가 무엇인지
### 1.3 측정 범위          ← 표 (2.2)
### 1.4 기존 데이터셋과 비교 (Table N)   ← 원문에 비교 표가 없으면 다른 논문의 비교 표를 출처와 함께 옮기거나, 2.1 항목으로 직접 만든다
## 2. 구축 파이프라인 (§N)  ← 단계 표 (2.3)
## 3. 주석 파일 구조       ← 파일 표 + 필드 표 + 원문 행 (2.4)
## 4. 분할·통계            ← 논문 수치 vs 공개 파일 (3장)
## 5. <관심 범주> 비중      ← site/config.json topics 기준 (2.5)
## 6. 예시                 ← 표 (2.6)
## 7. 벤치마크 결과 요약 (Table N)   ← 데이터셋이 벤치마크일 때만
## 8. 접근·보존            ← 표 (2.7)
## 9. 활용                 ← 첫 줄에 작성자 해석임을 한 번 밝힘 (4장)
## 10. 한계와 검토 사항     ← 한계 표 5~8행
### 계보와 다른 노트와의 관계  ← (2.8)
## 11. 관련 개념의 출처
## 부록: 그림·표 목록
## 노트에서의 사용         ← dataset-note 형식 그대로

관련: [[<비교 노트>]]

← [[데이터셋 목록]]
```

### 2.1 Basic info table

To the info table from `dataset-note`, always add the **시점** (viewpoint) row.

| 항목 | 내용 |
|---|---|
| 구축 논문 | [[노트\|약칭]] · 1저자 et al., 학회 연도 |
| 유형 | 영상 종류 + 라벨 종류 |
| 시점·도메인 | 1인칭 / 3인칭 / 혼합(비율), 촬영 환경, 연출 여부 |
| 규모 | 원문 수치 (판본 차이가 있으면 모두) |
| 주석 | 라벨 이름과 단위 |
| 수집 방식 | 원천 데이터, 자동/사람 주석, 주석자 수·시간 |
| 공개 | 링크, 라이선스 |

### 2.2 Measurement scope table

Put **what can and cannot be measured** with this data's labels in the same table. The reason something cannot be measured comes from the label definition.

| 질문 | 가능 여부 | 근거 |
|---|---|---|
| 상태 변화가 끝난 시점 | 가능 | `end_state` 구간 시작 |
| 끝 상태가 지속되는 시간 | 불가 | end 구간 끝이 clip 경계에 잘린다 (직접 확인 57.3%) |

### 2.3 Construction steps table

`| 단계 | 도구 | 설정 | 출력 |`. For each step, write the number remaining (e.g. 10,706 → 986 → 713).

### 2.4 Annotation file structure

- File table: `| 파일 | 내용 | 크기 |`
- Field table: `| 필드 | 의미 | 예 |`
- Source row: copy **one row verbatim** from the public file into a code block, and add the file path and the date checked. If one row does not show the structure (e.g. one row per second), add right below it a summary of the same file grouped into segments. If the file could not be opened, write "원문 행 확인 못 함" (source row not checked) and the reason.

### 2.5 Share of categories of interest

Give the count and share in the data of the action or object categories related to the note's topic (e.g. cutting with a knife, assembly steps, risky actions). If the categories are not fixed, pick the categories closest to the `site/config.json` topics and write one line on why you picked them. If you grouped source labels, add "(묶음은 노트 작성자 기준)" (grouping by the note author) and list every label put in the group. Use the category name as the section title ("## 5. 자르기 계열").

### 2.6 Examples table

| 예시 | 링크 | 대응 주석 |
|---|---|---|
| 공식 데모 | YouTube·mp4·GIF URL (없으면 "공식 데모 없음"과 확인한 곳) | – |
| 2.4의 원문 행 | 그 행의 영상 URL(시작 시각 포함) | 행 id |

If a description of a video's content was inferred from the file name, add "(파일 이름 기준)" (based on file name). If you could not confirm that a link is live, say so.

### 2.7 Access and preservation table

| 항목 | 내용 |
|---|---|
| 라이선스 | 데이터 / 주석 / 코드 각각 |
| 받는 방법 | 직접 다운로드 / 신청 양식 / 이메일 / 평가 서버 |
| 용량 | 영상·주석 각각 (HEAD 요청 등으로 확인한 값과 방법) |
| 보존 위험 | YouTube ID 기반이면 링크 소실, 테스트 라벨 비공개 등 |

### 2.8 Lineage

Write source → this dataset → derivatives on one line (`HowTo100M → HowToChange → WhereToChange, OSCBench`), then, for each dataset that has a note in the vault, one line on what it took from or passed to this dataset. This must agree with the "노트에서의 사용" tables of the source and derivative notes.

## 3. Counting it yourself

Paper numbers and public file numbers often differ. Count the annotation files yourself and put them side by side in chapter 4 as a `| 항목 | 논문 | 공개 파일 |` table.

- Download **text annotation files only**. Do not download videos or mask bundles.
- Check the size before downloading. Text annotation files of 20 MB or less that are public without login or application are downloaded without separate confirmation (an exception to the download confirmation rule in `dataset-note`). Put the names and sizes of downloaded files in the report.
- Do not download files over 20 MB or files that need an application or login; tell the person the size and source.
- Put downloaded files in an empty subfolder of a temporary working folder, and keep the scripts that read them in a different folder. Run Python with `python3 -I`.
- Add `(직접 확인: <파일>, <조건>, YYYY-MM-DD)` to every counted number.
- If it differs from the paper, use `> [!warning]` to give both values and possible reasons. If you could not confirm the reason, say so.

## 4. Uses section

- Write 3–6 lines of training or evaluation designs this data makes possible. Start the section with one line, `*이 절은 논문에 없는 노트 작성자의 해석이다.*`, and do not tag individual lines.
- Attach self-counted numbers to each design, such as the number of usable clips ("initial·end 모두 있는 novel clip 371개").

## 5. Tables and check

- Statistics and count tables have no metric direction, so `epoche check`'s ↑/↓ WARN remains. Unless it is a results table, do not add arrows; list those WARNs in the report.
- When copying a results table (Table N) from the building paper, follow "원문 표 옮기기" (copying source tables) in `deep-note`. In a dataset note you may copy only this dataset's column; note the omitted columns below the table.

## 6. Writing order

1. Read example.md, then read the building paper's source (`sources/<arxiv>/text.md`) or the building paper's deep note to the end.
2. Check the official repository README and the list of annotation files, and look at the size of the files to download (chapter 3).
3. Fill the chapter 2 skeleton from the top. Put self-counted numbers in sections 4, 5, and 9.
4. Pick figures, open them, then link them. Insert source blocks and check the sentences against the PDF.
5. Fix the note until `python3 epoche/epoche.py check <note>` finishes with no ERROR.
6. Do chapter 5 of `dataset-note`, "What to update together": the dataset index, the usage tables of the source and derivative notes, comparison notes. For existing notes, show what will change first.

## 7. Report

- List of files created or changed
- The example's section list and your note's section list side by side (do not do the table-list report from `deep-note`). Which required sections from chapter 2 and which table rows in 2.1 and 2.7 were left as "기술 없음" (not described), and why
- Self-counted numbers and how they were counted, downloaded files and their sizes
- Remaining WARNs and why, and anything not confirmed

## 8. What not to do

- Do not download raw videos or masks. Do not put downloaded annotation files in the repository.
- Do not rewrite the method and experiment explanations from the paper deep note. Link to it.
- Do not make up statistics from file names or memory. Mark values read off a figure as "근사값(Fig. N에서 환산)" (approximate, converted from Fig. N).
- Do not include internal company material or company-perspective evaluations.
