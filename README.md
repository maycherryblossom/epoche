# epochē

A personal research radar. AI agents collect papers, news, and hands-on reports on the topics you care about. You skim them on one page, then turn the ones worth keeping into linked notes in Obsidian.

![Screenshot of the epochē reading page](docs/screenshot.png)

The page, the summaries, and the note templates are written in Korean. The code and setup are language-agnostic, so you can change the topics and the writing rules to suit your own field.

## How it works

```
collect (agent)  →  site/*.json  →  reading page  →  Obsidian inbox  →  notes, datasets, surveys
```

1. An AI agent searches arXiv, news sites, and communities, and writes short summaries into JSON files under `site/`.
2. The reading page (plain HTML, no build step) shows everything by date, with filters for topic and source.
3. Papers you want to keep go to your Obsidian inbox with one click, or with `epoche add`.
4. The agent fills in the notes: a structured summary, the datasets used, and links to related notes.

What to collect is set in one file, `site/config.json`. How the agent should work is written as plain-text instructions in `skills/`. Scripts handle the deterministic parts (arXiv queries, venue checks, note files). The agent handles the judgment parts (picking items, writing summaries).

## Requirements

- Python 3.11 or later (standard library only)
- A browser
- Any coding agent that can read files in a folder: Claude Code, Codex CLI, Gemini CLI, Cursor, GitHub Copilot, and so on
- Node.js 18 or later, only for running the tests

## Getting started

```bash
git clone https://github.com/maycherryblossom/epoche.git
cd epoche
python3 -m http.server -d site 8000
```

Open http://localhost:8000. The repository ships with a few example items so you can see the page right away.

There are three ways to use it. You can combine the second and third.

| Option | What you do |
|---|---|
| Just look | Browse the example data. Nothing else to set up. |
| Use the shared list | Pull the daily list from this repository and let your agent write the summaries. |
| Collect your own | Edit `site/config.json` with your topics and have your agent collect from scratch. |

### Using the shared list

The `list/` folder holds what was collected here each day. It contains facts only: date, category, paper title and authors, source, and link. Summaries, headlines, and thumbnails are left out on purpose. Your agent opens each source and writes its own summary.

```bash
git remote add upstream https://github.com/maycherryblossom/epoche.git
git fetch upstream
git checkout upstream/main -- list/
```

Then ask your agent to "fill from the shared list".

### Collecting your own

Edit these parts of `site/config.json`:

- `topics`: the topics and keywords used to tag and filter items
- `collect.papers.queries`: arXiv search queries, in arXiv API syntax
- `collect.papers.seeds`: arXiv IDs of papers you consider central. The collector follows their citations and recommendations, which catches papers whose titles do not contain your keywords.
- `collect.news`: a one-line description of your field, sources to check, and search terms
- `inbox`: your Obsidian vault name and inbox folder

Clear the example data by setting `site/data/papers-etc.json`, `site/feed.json`, and `site/social.json` to `[]`. Then ask your agent to collect today's papers or today's news.

## Working with an agent

Open the repository folder in your agent. Every agent is pointed to `AGENTS.md`, either directly or through `CLAUDE.md` and `GEMINI.md`. That file lists what the agent can do and which instructions to follow. The instructions live in `skills/<name>/SKILL.md` and use the [Agent Skills](https://agentskills.io) format. Agents that support skills pick them up automatically, and the rest read them from the table in `AGENTS.md`.

| Skill | Use it to |
|---|---|
| `collect-news` | Collect today's news and hands-on reports into `site/feed.json` and `site/social.json` |
| `collect-papers` | Collect today's papers into `site/data/papers-etc.json` |
| `fill-from-list` | Add items from the shared list and write their summaries |
| `write-summary` | Rules for every short summary (tone, length, numbers, attribution) |
| `paper-note` | Fill an inbox note with a summary, a key-facts table, datasets, and related notes |
| `deep-note` | Write a full section-by-section note on one paper |
| `dataset-note` | Keep one note per dataset, plus an index and comparison notes |
| `topic-survey` | Maintain a survey note per topic: taxonomy, reading order, comparisons |
| `link-notes` | Record how notes relate and update the related notes together |

Example requests: "Collect today's papers", "Fill the inbox note for 2611.33764", "Update the dataset notes for this paper".

## Notes in Obsidian

```bash
cp epoche/epoche.example.toml epoche/epoche.toml   # set your vault path (not tracked by git)
python3 epoche/epoche.py add 2611.33764            # create an inbox note with metadata
python3 epoche/epoche.py venue "Paper title"       # check whether a paper was accepted at a venue
```

Each paper note carries relation fields in its frontmatter: `builds_on`, `compares_with`, `related`, and `datasets`. Obsidian's graph view and backlinks show the connections, and Dataview can query them.

The agent shows you its proposed changes before it edits an existing note.

The notes are plain Markdown with YAML frontmatter, so other Markdown-based tools can read them. Wikilinks (`[[...]]`) and callouts (`> [!note]`) are Obsidian conventions. If your tool does not support them, tell your agent which link style to use.

## Daily automation

Keep a separate clone for collection, so the automated runs never touch your working copy:

```bash
git clone https://github.com/<you>/epoche.git ~/radar-collector
REPO=~/radar-collector AGENT=claude bash ~/radar-collector/automation/collect.sh
```

`AGENT` can be `claude`, `codex`, or `gemini`. To run it daily, use `automation/launchd.example.plist` on macOS or a cron entry on Linux.

The agent reads untrusted web pages, so the script limits what it can do:

- The agent cannot run commands and can only edit the data files.
- Candidate searches and venue checks run in the script, before and after the agent.
- A run is thrown away if anything other than the allowed data files changed.
- Commits and pushes are made by the script, never by the agent.

Run it locally if you can. Cloud agents often block the sites the collector needs to open.

## Project structure

```
site/          reading page, config.json, and data files
list/          shared daily list (facts and links only)
skills/        instructions for the agent, one folder per task
AGENTS.md      entry point for agents
scripts/       arXiv candidates, shared list, collection checks
epoche/        Obsidian note creation and venue checks
automation/    daily collection script and launchd example
```

## Content guidelines

- Figures, PDFs, and full texts stay in your local vault. They are never committed.
- Summaries are written fresh. They do not copy or directly translate abstracts or articles.
- A venue is named only when it can be confirmed through OpenReview or OpenAlex. Otherwise the paper is listed as arXiv.
- Only publicly available information goes in.

## Tests

```bash
node --test site/tests/inbox.test.mjs site/tests/items.test.mjs
python3 -m unittest scripts/test_paper_candidates.py scripts/test_shared_list.py scripts/test_collect_guard.py epoche/test_epoche.py
```

## License

- Code (`site/*.js`, `site/*.html`, `site/*.css`, `scripts/`, `epoche/`, `automation/`): [MIT](LICENSE)
- Documentation, skills, and the summaries in the example data: [CC BY 4.0](LICENSE-docs)
- `list/` holds bibliographic data and links. The papers and articles it points to belong to their authors.
