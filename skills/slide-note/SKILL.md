---
name: slide-note
description: Use when turning one paper into a seminar slide deck (Marp Markdown; Background / Method / Results / Analysis / Discussion; original figures and tables from the paper, with their captions).
---

# Slide note style guide (slide-note)

These are the rules for turning one paper into a seminar slide deck. Make one file per paper and do not combine it with other papers. For a long commentary, use `deep-note`; for a one-screen summary, use `paper-note`.

**Output language:** slide bullets are written in Korean, with technical terms and quotes from the paper kept in English; slide titles are written in English (see sections 4 and 5).

The reference standard is Stanford and MIT lecture slides and oral-presentation slides at AI conferences. Do not make a summary. Make a deck that is **detailed and complete enough for the presenter to present the paper faithfully to the original**. Do not leave out the Method, the evaluation setup, or the results.

The format is [Marp](https://marp.app) Markdown. It is standard Markdown, so it reads as a note in Obsidian, Notion, and GitHub, and `marp-cli` exports it to PDF, HTML, and PPTX.

## 0. Input and output

- **First read [example.md](example.md) to the end.** Match its slide order, titles, amount of content per slide, bullet style, figure layout, and speaker notes.
- Input: an arXiv ID (or a PDF). If a `deep-note` or `paper-note` for the same paper exists, read it first and keep the numbers consistent with it.
- Getting the source: `uv run --with pymupdf python3 epoche/epoche.py fetch <arxiv>` (PyMuPDF is required for the PDF and its figures) → `text.md`, `fig-NN.png`, `figures.md`, `paper.pdf` in `sources/<arxiv>/`. **Read `text.md` to the end before writing.**
- Output:
  - Slides: `<papers>/<topic>/slides/NN-<짧은-이름>.md`
  - Figures: `<papers>/<topic>/figures/NN-<짧은-이름>/` (versions with captions are `fig-NN-cap.png`, `table-NN-cap.png`)
  - Preview: `NN-<짧은-이름>.pdf` in the same folder
- Use the same `NN` and name as the deep-note for the same paper. Use the same figure folder as the deep-note too.

## 1. Decide the talk structure first and get it confirmed

Before making slides, decide what to convey and in what order. Do not copy the paper's section headings one slide at a time.

1. Write the storyline of the talk as one paragraph: what is the problem → what is proposed → does it work → why does it work → what remains.
2. Write the slide list: `번호 · 섹션 · 제목 · 넣을 원문 그림/표 · 전달할 메시지 한 줄` (number · section · title · original figure/table to include · one-line message to convey).
3. Make the slides **only after showing this list to the user and getting it confirmed**.

## 2. Frontmatter

Copy the frontmatter of [example.md](example.md) (from `marp: true` to the end of `style`) as is. Do not change font size, margins, or colors from paper to paper.

## 3. Slide order and sections

| Section | Slides | Content |
|---|---|---|
| (title slide) | 1 slide | Short name, original title, authors · affiliations · arXiv ID with version, e.g. 2605.24526v1 (YYYY-MM), **Task** in 1–2 lines, **Outline** in one line |
| Background | 4–10 slides | Task definition → the benchmarks used (what they contain and how they were built, with original figures/tables) → evaluation method and metrics (what is counted, according to the official code) → previously reported performance (tables from the original papers; for the latest results, state the cited source and version) → where existing approaches fail (with numbers) |
| Method | divider + 3–5 slides | One slide on the overall architecture → one slide per component → what it controls and what it doesn't, cost |
| Results | divider + 2–3 slides | Main results, metrics that did not improve |
| Ablation / Analysis | divider + 2–4 slides | Effect of each component, mechanism analysis, shortcut checks |
| Limitations | 1 slide | Limitations stated by the authors + numbers |
| Takeaways | 1 slide | Numbered list of 3 lines |
| Discussion | divider + 2–3 slides | Discussion questions. Comparisons with other papers and data |

- In the task definition, state whether the task is proactive (the model decides on its own when to speak) or QA (it answers when a question comes in).
- Put a divider slide (`<!-- _class: divider -->`) where the section changes. Write divider titles as a question or a short sentence: `# Does it work?`, `# Why does it work?`, `# Then train on exactly those moments`.

## 4. Titles

- **Put the section name in front of the title.** Only the section name is navy.
  ```markdown
  ## <span class="sec">Method:</span> Paired negatives
  ## <span class="sec">Ablation:</span> Clean cuts false alarms, notdone delays confirmation
  ```
  Section names to use: `Background`, `Method`, `Results`, `Ablation`, `Analysis`, `Discussion`. Limitations and Takeaways slides are titled just "Limitations" / "Takeaways", with no section-name prefix.
- After the section name, write the slide's **question or claim** in English. Take the wording from the paper as is: `A timer beats every published model`, `Does it actually look at the video?`.
- Do not use titles whose meaning gets blurred by translating them into Korean. Revised examples:

| Title not used | Title used |
|---|---|
| 영상을 보지 않는 시계 | Background: A timer beats every published model |
| 시계가 점수를 얻는 이유 | Background: Why do models end up inside? |
| 공개 결과 | Results: A 2B model moves beyond the frontier on both benchmarks |
| 쌍이 통제하는 것 | Method: What the pair controls, and what it doesn't |

## 5. Body

- **Do not put a subtitle line under the title.** Do not put a bottom summary bar (a labeled box like "Key insight:" or "Problem:") either. Attaching the same frame to every slide makes the slides look AI-generated.
- One original figure/table + 2–5 bullets.
- Bullets **quote the source sentences almost verbatim, but cut short.** Connect them in Korean, and put the original wording in quotation marks, in English as is.
  ```markdown
  - 규칙: "25 s into every step it raises an alarm, and at 30 s it declares the step complete" → F1 **0.373** vs 공개 최고 **0.27**
  - **silence** (6,315): "every 20 s inside a step, away from any annotated event" → "NO"
  ```
- If there is a source sentence that serves as the slide's conclusion, put it as the last bullet (not on every slide).
- Write each bullet with **the point you want to convey first, in Korean**. Put in quotation marks only a short expression (one phrase) from the source that supports that point. Do not leave a long English sentence alone without explanation.
- When citing another paper, put only a number like `[1]` in the body and attach an MLA-format reference at the bottom of that slide. Put `.ref { position: absolute; left: 52px; right: 110px; bottom: 14px; font-size: 15px; color: #000; line-height: 1.3; }` (black text, readable size) in the frontmatter style and write `<div class="ref">[1] Bhattacharyya, Apratim, et al. “Title.” <i>Venue</i>, 2025.</div>`. On slides with a right-side figure (`bg right`), use `style="right:24px"`. Use the same number for the same paper throughout the deck.
- On Discussion slides, write the discussion question as the last bullet with `**Q.**`.
- Put detailed numbers, appendix results, and less important comparisons in the speaker notes (`<!-- … -->`).

### Writing style

- Use the "~함" style (Korean sentences ending in the nominal "~함" form). One point per bullet.
- Keep technical terms in English: per-step protocol, anchor, time stamp, frontier, false alarm, paired negative.
- **Do not translate the paper's metaphors literally into Korean and use them as the subject.** Even if the source says "the clock", do not write something like "시계가 점수를 얻는다" ("the clock earns points"); write what actually operates and how it operates.

| 모호한 표현 | 고친 표현 |
|---|---|
| 시계가 점수를 얻음 | 첫 확인만 ±15초 안에 들면 인정되므로, 경과 시간만 보고 말할 시점을 고르는 규칙도 점수를 받음 |
| 영상을 보지 않는 정책 | 프레임을 입력으로 쓰지 않고 "시작 25초에 경보, 30초에 완료 확인"만 하는 규칙 |
| 모델이 시계를 따라감 | time stamp만 2배·절반으로 바꿔도 실수 판별 AUROC가 0.971 → 0.79–0.80으로 떨어짐 |
| 같은 녹화·같은 경과시간 오답 예시 | YES 예시마다 같은 영상의 다른 단계에서 "단계 시작 후 경과 시간"이 같은 시점을 NO 예시로 짝지음 |
| 남길 토큰을 정함 | 메모리에 저장할 visual token을 고름 |
| 관련 있는 과거 구간만 고름 | 후보 12개 → 같은 Video-LLM이 후보마다 Yes logit − No logit → 2.2 이상 최대 4개 |

- Keep source terms in English when they read awkwardly in Korean: annotated mistake instead of "주석된 실수", time-matched pairs instead of "같은 경과 시간 쌍", typical duration instead of "전형 길이". Conversely, write words that are fine as everyday Korean in Korean: check → 확인.
- Do not leave out "who does what".
- Define a term where it first appears.
- Give numbers exactly as in the source, together with what they are compared against and the direction: "IC-Acc 14.4 → 59.0". Before giving a score, state what that score measures.
- Also report non-significant differences, metrics that did not improve, and increased costs.
- Use emphasis (`**…**`) only for key numbers and terms. When a Korean particle directly follows bold text, as in `**91%**가`, the bold does not render, so rephrase the sentence.
- Put the writer's own interpretation only on Discussion slides, and do not tag individual bullets. Other slides contain only what the paper says.
- Do not join two phrases with `·` in a slide title.

## 6. Figures and tables

- **Put an original figure, table, or video frame on every content slide.** Do not include tables or diagrams you made yourself. Rewriting a source paragraph as a Markdown table also counts as a table you made yourself. In that case, write it as bullets quoting the source.
- **Include the original caption.** Put the caption below a figure and above a table (the same layout as the paper). Do not rewrite the caption; crop it from the PDF and attach it.
- If emphasis is needed, draw a red outline box on the original figure (`fig-NN-hl.png`). Otherwise do not alter the original.
- If a figure element really needs an explanation, add short, plain black text (no styling) in the **empty margin outside** the figure, and if there is something to point at, draw only a thin arrow. Leave the figure layout as is, and do not use colored boxes, speech bubbles, or highlight colors. Do not rewrite in Korean words already written in the figure (e.g., `tie / wrong / right` inside the figure). Add only information that is not in the figure (e.g., what the numbers are probabilities of). Even when you add an explanation, keep the bullets as they are.
- Use only two layouts.
  - **Figure + bullets below**: `![h:400](../figures/NN-이름/fig-02-cap.png)`. Fit it by height (`h:`). With 2 bullet lines use h:400; with 3–5 lines, around h:330.
  - **Figure on the right + bullets on the left**: `![bg right:38% fit](../figures/NN-이름/table-s12-cap.png)`. For tall tables, or when the bullets are long.
- If the caption text becomes too small to read (figure height under 200px), use the figure without its caption on that slide, and put the captioned version of the same figure on another slide.
- Write image paths as standard Markdown relative paths. Do not use Obsidian wikilinks (`![[...]]`).

### Cropping

Crop from the PDF at 3x. Do not guess coordinates; read block positions with PyMuPDF to set them.

```python
import pymupdf, re
d = pymupdf.open("sources/<arxiv>/paper.pdf")
for i, p in enumerate(d):
    for b in p.get_text("blocks"):          # (x0, y0, x1, y1, text, ...)
        if re.match(r"(Figure|Table)\s*S?\d", b[4].strip()):
            print(i, [round(v) for v in b[:4]], b[4][:60])
# crop the figure area + caption block in one go, or crop them separately and stack them vertically
p.get_pixmap(matrix=pymupdf.Matrix(3, 3), clip=pymupdf.Rect(x0, y0, x1, y1)).save("fig-02-cap.png")
```

- Check whether the block right below the caption block is a continuation of the caption or body text.
- **Open each cropped figure one by one.** The table header row or the last line of the caption is often cut off.
- Keep figures only in the vault; do not upload them to the public repository.

## 7. Preview and checks

```bash
npx -y @marp-team/marp-cli@4.1.2 "NN-이름.md" --html --allow-local-files --pdf </dev/null
```

- `--html` is needed for `<span class="sec">` to show. Without `</dev/null` it can hang in the background.
- Open the PDF as an image per page (view a contact sheet of 6 slides at a time, and open suspect slides at full size). If something overflows, reduce the figure height or move bullets to the notes.
- In your report, include the slide list (number · title · figure included) and the result of the overflow check. If you could not check, say so.

## 8. What not to do

- Do not combine multiple papers in one file. If a comparison is needed, write it in `topic-survey`.
- Do not write numbers that are not in the source, or conference names you have not verified.
- Do not attach the same decorative frame (subtitle line, bottom summary bar, section tag box) to every slide.
- Do not include internal company material.
- When changing an existing note, show the changes first and make them reversible. Report newly created files as a list.
