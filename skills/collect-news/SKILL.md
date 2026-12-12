---
name: collect-news
description: Use when collecting today's news and hands-on reports into site/feed.json and site/social.json. Interests are read from collect.news in site/config.json.
---

# News and hands-on report collection (collect-news)

**Output language: titles (`title`) and summary lines (`pts`) are written in Korean.**

These are the rules for finding new news and hands-on reports every day and adding them to `site/feed.json` (news) and `site/social.json` (hands-on reports). They are written so that any AI agent gets the same result. **What you are interested in lives in `site/config.json`, not in this file.** When interests change, edit only the config.

## 0. Input and output

- Interests: `site/config.json`
  - `collect.news.about`: one line describing the field of interest
  - `collect.news.sources`: where to look (`news`, `community`)
  - `collect.news.keywords`: search terms to rotate through
  - `collect.news.days`: how many days back to look (default 3)
  - `collect.news.per_day`: range of items per day (`feed`, `social`)
  - `collect.news.exclude`: topics not to include
  - `tabs[key=feed].categories`, `tabs[key=social].categories`: item category `th`
- Output: new items added at the front of the two files

## 1. What to include

**News (`feed.json`)**: `th` follows the categories in the config. Defaults:
- A Scenario: a concrete usage scene a company has published (launch post, docs, demo, case study). Who does what, in what order, under what limits, step by step.
- B Hands-on report: a long first-hand usage review on a blog, review site, or video.
- C Deals and news: contracts, partnerships, investments, acquisitions, pilot deployments, notable launches, policies that directly affect products.

**Hands-on reports (`social.json`)**, defaults:
- A How-to: settings, workflows, or prompts you can follow
- B Review: an assessment from actually using it
- C Problems and discussion: breakages, incidents, community debates

Prefer posts that describe something a real person did. Notable experiences from comments also go into the lines.

## 2. Finding items

1. Read both files first and check which urls and events are already there.
2. Search by rotating through `sources` and `keywords`. Do not rely on one aggregator site.
   - Hacker News: `https://hn.algolia.com/api/v1/search_by_date?query=<query>&tags=story&numericFilters=created_at_i><unix time N days ago>,points>30` (also `tags=ask_hn`, `show_hn`). Comments are at `news.ycombinator.com/item?id=...`
   - GeekNews: `https://news.hada.io/`
   - For sites that do not open (e.g. Reddit), use only what is actually visible in search results, and do not get around blocks.
3. Only items from the last `days` days. The same event appears only once across both files.
4. Prefer primary sources (company announcements, original posts), and open the source to confirm concrete details (dates, numbers, prices, limits). **If you cannot open the source and cannot confirm it through search results either, do not include it.**
5. Leave out trivial items. When in doubt, do not include it.

## 3. Writing items

```json
{"d":"2026-12-02","th":"C","ag":false,"who":"회사 / 제품","title":"한국어 제목","pts":["첫 줄","둘째 줄"],"src":"출처 이름","url":"https://..."}
```

- Hands-on reports add `"pf"` (platform name: Hacker News, Reddit, X, YouTube, 브런치, etc.).
- `d`: the actual event or posting date.
- `ag`: `true` if it covers AI that plans and acts on its own on behalf of the user.
- Do not write `tg` or `img` (the site adds topic tags from the `topics` keywords).
- Write `title` and `pts` **following the news and hands-on report rules in `skills/write-summary/SKILL.md`**. Do not copy sentences from the source. Before submitting, go through the checklist in chapter 4 of that file.

## 4. Saving and checking

1. Put new items at the **front** of each file (newest on top). Keep all existing items. Keep the file format (one object per line).
2. Check:
   ```bash
   python3 -c "import json;[json.load(open(f)) for f in ['site/feed.json','site/social.json']];print('ok')"
   ```
3. Commit message: `피드 업데이트 YYYY-MM-DD`. Do not touch anything other than the two files. In automated runs (`automation/collect.sh`), the script commits and pushes, so do not do it.
4. Work report: per file, the titles added, sites that did not open, and candidates left out because they could not be confirmed.

## 5. What not to do

- Do not write non-public information or internal company material.
- Do not write opinions about what a particular company should do.
- Do not copy long passages from articles or posts. Do not save images.
- Do not write interests (sources, search terms) in this file. Write them in `site/config.json`.
