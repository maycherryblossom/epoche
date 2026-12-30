---
name: fill-from-list
description: Use when bringing papers, news, and hands-on reports from the shared list (list/) into your own site data. The list holds only titles, facts such as dates and categories, and links, so open each source and write the summaries and titles yourself following the write-summary rules. Use instead of, or together with, direct collection (collect-news, collect-papers).
---

# Filling from the shared list (fill-from-list)

**Output language: the summaries and titles you write (`hook`, `s`, `title`, `pts`) are in Korean.**

The shared list holds the **facts** of items someone collected each day: date (`d`), category (`th`), whether it is about agents (`ag`), paper title, authors, and venue (`t`, `au`, `v`), company, source, and platform (`who`, `src`, `pf`), a one-line title for news and hands-on reports (`title`), and link (`url`).
It does not contain summaries or thumbnails. Text and images involve copyright and attribution, so **the receiving side opens the source and writes them itself, and makes thumbnails on its own machine.**

## 0. Updating the list

- List files (one object per line, newest on top) and where they go:

| List | My data file | Kind |
|---|---|---|
| `list/papers.json` | `site/data/papers-etc.json` | Venue and arXiv papers (collected daily) |
| `list/papers-tap.json` | `site/data/papers-tap.json` | ACM TAP papers |
| `list/papers-chi.json` | `site/data/papers-chi.json` | CHI 2026 papers |
| `list/papers-siggraph.json` | `site/data/papers-siggraph.json` | SIGGRAPH papers |
| `list/startups.json` | `site/data/startups.json` | Startups (YC, Naver D2SF, etc.) |
| `list/feed.json` | `site/feed.json` | News |
| `list/social.json` | `site/social.json` | Hands-on reports |
- If you are using a fork or clone of this repository, pull only `list/` from the original repository:
  `git fetch upstream && git checkout upstream/main -- list/`
  (`upstream` is the original repository. If it does not exist, `git remote add upstream <원본 저장소 주소>` (the original repository's URL).) Do not touch your own `site/`.

## 1. Choosing what to do

```bash
python3 scripts/shared_list.py todo --out /tmp/todo.json
```

- Only items whose `url` is not already in your data (`site/data/papers-etc.json`, `site/feed.json`, `site/social.json`) and that are not recorded in `skipped.json` come out. So even when you pull the list again, **only new items** come out.
- If very old items come out too, cut them off with `--since <YYYY-MM-DD>`.
- Topic tags are not in the list. Whether an item fits your interests is judged in chapter 2, by looking at the source, against your own `site/config.json`.
- `th` (category code) is the tab categorization of the person who made the list. If your config's `tabs[].categories` are the same, use it as is; if they differ, choose again.
- Do about 30 items at most at a time. Do the rest next time. The venue paper lists (TAP, CHI, SIGGRAPH) have hundreds of items, so at first, choose from the categories (`th`) closest to your interests.

## 2. Filling one item at a time

1. Open the `url`. If it does not open, or its content differs from the list information (a different post, deleted), **do not include it** and note it in the report list.
2. If it does not fit your interests (`site/config.json`), do not include it. Do not include something just because it is on the list.
   Record items you did not include so they do not come up again (do not record items that did not open; they may open later):
   `python3 scripts/shared_list.py skip <url...> --reason "관심사 밖"`
3. Write the text. The rules are in the `write-summary` skill:
   - Papers: `hook`, `s`. Assign a new `id` following your file's rules.
   - Startups: `hook` (a noun phrase saying what they build), `s` (1–2 sentences: what the team does, and facts found in the source such as founding year, location, size). `img` is `false`.
   - News and hands-on reports: `title`, `pts`. The list's `title` may be used after checking it against the source.
4. Use the list's fact fields as they are, but if they differ from the source, follow the source (date, venue name, etc.). Write a venue name only when confirmed.
5. Set `tg` using topic ids from your config. If it is hard to decide, leave it out (the site adds tags from keywords).
6. Do not write thumbnails (`img`, `f`, `w`, `h`) by hand. `epoche thumbs` fills them in chapter 3.

## 3. Adding and checking

- Put items at the front of each file (newest on top) and keep existing items. Keep the one-object-per-line format.
- Check that the files read as JSON: `python3 -c "import json;[json.load(open(f)) for f in ['site/data/papers-etc.json','site/feed.json','site/social.json']]"`
- Make paper thumbnails. This saves the paper's Figure 1 as `site/img/<arxiv>.jpg` and fills `img`, `f`, `w`, `h` in the item. Image files are kept out of the repository by `.gitignore`.
  ```bash
  python3 epoche/epoche.py thumbs
  ```
  Without PyMuPDF, only papers that have figures in their arXiv HTML work (`python3 -m pip install pymupdf`). If you cannot run commands, skip this and note it in the report.
- Report: per file, the items added, items left out because they did not open, the number of items left out because they did not fit your interests, and the number of papers that got thumbnails.
