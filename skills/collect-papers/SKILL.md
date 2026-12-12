---
name: collect-papers
description: Use when finding today's new papers and adding them to site/data/papers-etc.json. Candidates are gathered with scripts/paper_candidates.py and selected by the topics, search queries, and seed papers in site/config.json.
---

# Paper collection (collect-papers)

**Output language: `hook` and `s` are written in Korean. `t` keeps the paper's official English title.**

These are the rules for finding new papers every day (or once a week) and adding them to the site's `site/data/papers-etc.json`. They are written so that any AI agent gets the same result. **What you are interested in lives in `site/config.json`, not in this file.** When interests change, edit only the config.

## 0. Input and output

- Interests: `site/config.json`
  - `collect.papers.queries`: groups of arXiv search queries (`name`, `q`)
  - `collect.papers.seeds`: seed papers (arXiv numbers). The collector follows papers that cite them and papers similar to them. Papers without keywords in their titles (e.g. StreamBridge, StreamDLM) are caught this way
  - `collect.papers.days`: how many days back to look
  - `topics`: topics of interest P1–P8 and their keywords (the selection criteria)
  - `tabs[key=etc].categories`: item category `th` (A–G)
- Output: new items added at the front of `site/data/papers-etc.json` (at most `max_per_run`, default 8)

## 1. Gathering candidates (script)

```bash
python3 scripts/paper_candidates.py --out /tmp/paper-candidates.json
```

- The script removes papers already on the site (by arXiv number and title).
- `why` says where each paper was found. Papers caught by several routes (2 or more entries in `why`) are usually more relevant.
- On first use, or after adding a new seed paper, do one wide sweep with `--days 400`.
- Network hosts: `export.arxiv.org`, `api.semanticscholar.org` (for venue checks, `api2.openreview.net`, `api.openalex.org`)

## 2. Selecting (AI)

Read the candidates' titles and abstracts and select. Criteria:

1. It falls **directly** under at least one of the `topics`. If only the keywords overlap and it is a different field, leave it out (e.g. "streaming" meaning video transmission or compression, "world model" used only for game engines or autonomous driving).
2. Prefer papers with **something to reuse**, such as a method, benchmark, dataset, or user study.
3. Prefer papers in the same line of work as a seed paper (papers solving the same problem a different way, benchmarks that evaluate it).
4. If there are several similar papers in the same week, focus on the most representative one and save the item count on the rest.
5. If a seed paper itself is not on the site, add it too.

When in doubt, do not include it. For each selected paper, leave one line in the work report on why it was selected.

## 3. Venue check (script)

> In automated runs (`automation/collect.sh`), the agent does not run commands. The script extracts the candidates in advance, so leave `v` as `"arXiv"`; the script then checks the venue of new papers and corrects it. Below is the method for when a person runs it by hand.

```bash
python3 epoche/epoche.py venue "Official English title" "Alternative title" …
```

- If `venue` returns a result, write that venue and year (e.g. `NeurIPS 2025 poster` → `"NeurIPS 2025"`).
- If not, `"arXiv"`. If the authors only wrote "Accepted to …" in Comments, also leave it as `"arXiv"` (venue names only when confirmed).
- "CoRR" on OpenReview is arXiv, so it is not a venue.

## 4. Writing items (AI)

Same format as existing items.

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

- `th`: the single best fit from `tabs[key=etc].categories`.
- `id`: the next number after the largest `eNN` in the file.
- `d`: arXiv first publication date (`published`).
- `au`: two authors + "외" (et al.). If there are two or fewer, all of them.
- `ag`: `true` if it covers agents that plan and act on their own on behalf of the user.
- Do not write `tg`, `img`, `f`, `w`, or `h`. The site adds topic tags from the `topics` keywords, and thumbnails are made locally by a person with `python3 epoche/epoche.py thumbs` (not during daily automated collection).

Write `hook` and `s` **following the paper rules in `skills/write-summary/SKILL.md`** (prior limitation → method → experimental setup → results → caveats, ~다 style, do not copy the abstract, numbers together with what they are compared against). Before submitting, go through the checklist in chapter 4 of that file once.

## 5. Saving and checking

1. Put new items at the **front** of `papers-etc.json` (newest on top).
2. Check that the JSON is not broken and that the same `url` does not appear twice.
   ```bash
   python3 -c "import json;L=json.load(open('site/data/papers-etc.json'));u=[d['url'] for d in L];assert len(u)==len(set(u));print(len(L))"
   ```
3. Commit message: `papers: 새 논문 N건 (YYYY-MM-DD)`. Do not touch anything other than this file. In automated runs (`automation/collect.sh`), the script commits and pushes, so do not do it.

## 6. What not to do

- Do not upload figures or PDFs to the repository (licenses differ from paper to paper).
- Do not copy long passages from abstracts or full texts.
- Do not write an unconfirmed venue name in `v`.
- Do not write interests (search queries, seed papers) in this file. Write them in `site/config.json`.
