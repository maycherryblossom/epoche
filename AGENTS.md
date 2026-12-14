# Rules for AI agents

Any AI agent that opens this repository (Claude Code, Codex, Gemini CLI, Cursor, Copilot, and so on) reads this file first.

## Skills

Working rules live in `skills/<name>/SKILL.md`. They use the [Agent Skills](https://agentskills.io) format (`name` and `description` in the frontmatter), so agents that support skills find them on their own, and agents that do not can read the matching file from the table below and follow the same rules. **There is exactly one copy of the rules, in `skills/`.** The per-agent folders (`.claude/skills`, `.agents/skills`) are links to that folder.

Notes and the site's data text (titles, summaries) are written in Korean, as each skill specifies. The skill files themselves are in English.

| Request | Skill |
|---|---|
| Collect today's news and hands-on reports | `skills/collect-news/SKILL.md` |
| Collect today's papers | `skills/collect-papers/SKILL.md` |
| Fill my data from the shared list (`list/`) | `skills/fill-from-list/SKILL.md` |
| Write or rewrite a short summary (site) | `skills/write-summary/SKILL.md` |
| Fill an inbox paper note (summary note) | `skills/paper-note/SKILL.md` |
| In-depth note on one paper | `skills/deep-note/SKILL.md` |
| Presentation slide note for one paper (Marp) | `skills/slide-note/SKILL.md` |
| Dataset notes, dataset index, dataset comparisons | `skills/dataset-note/SKILL.md` |
| In-depth note on one dataset (including counting the annotation files) | `skills/dataset-deep-note/SKILL.md` |
| Topic survey (taxonomy, reading order, comparisons, products) | `skills/topic-survey/SKILL.md` |
| Relations between notes, updating together, checks | `skills/link-notes/SKILL.md` |

- All writing follows the tone, number and claim-attribution rules in `write-summary`.
- After writing a vault note, follow section 2 "Updating together" in `link-notes`.

## Rules

- Read interests (topics, search terms, seed papers, sources) from `site/config.json`. Do not write them into skill files.
- Read the vault location from `epoche/epoche.toml` (`vault`, `papers_folder`). This path is `<papers>` in the skills.
- Collection changes only the data files (`site/data/*.json`, `site/feed.json`, `site/social.json`). `list/` is produced only by `scripts/shared_list.py export` (never edited by hand). Change page code and skills only when a person asks.
- Data files hold one object per line, newest first. After editing, confirm the file still parses as JSON.
- Do not include anything you could not confirm by opening the source. Do not make up papers or articles from memory.
- Do not put figures, PDFs or full source texts in the repository.
- When writing paper notes (`paper-note`, `deep-note`), first fetch the text and figures into `sources/<arxiv>/` with `uv run --with pymupdf python3 epoche/epoche.py fetch <arxiv>` before reading the web directly (without PyMuPDF the PDF and its figures are skipped), and after writing, fix the note until `python3 epoche/epoche.py check <note>` finishes without ERROR. The `example.md` in each skill folder is the reference note.
- Never force-push.
- When changing an existing note in the Obsidian vault, show the changes first and keep them reversible. Report newly created files as a list.
