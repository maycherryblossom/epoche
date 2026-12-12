---
name: link-notes
description: Use when linking the vault's paper, dataset, and survey notes to each other and updating them together. It defines what the relation fields between notes (builds_on, compares_with, related, datasets) mean, which notes to update together after adding a new note, and how to check the relations.
---

# Linking notes (link-notes)

For notes to work as knowledge, the relations between them must be recorded under **fixed names**. Only then can Obsidian's graph, backlinks, and Dataview, as well as the next AI that reads the notes, follow them with the same meaning.

**Output language:** the notes are in Korean. Refer to their sections by the exact Korean names given below ("관계", "다른 노트와의 관계", `## 내 메모`); field names stay in English as given.

## 1. Relation fields

Put them in the paper note's frontmatter. The value is a list of wikilinks: `builds_on: ["[[01-abc]]"]`.

| Field | Meaning | When to add |
|---|---|---|
| `builds_on` | A method this paper directly extends or takes in as a component | When the paper's text says "we build on / extend X" |
| `compares_with` | A method compared against as a baseline in the experiments | When it appears as a row in a results table |
| `related` | Work that solves the same problem in a different way | The paper does not have to cite it. The writer's judgment |
| `datasets` | Datasets used for training, evaluation, construction, or as a source | Only those that have a dataset note. Use the naming from the `dataset-note` rules |

- Add only items that have a note in the vault. For papers without a note, write the name and link in the body's "관계" (relations) section.
- Write relation **fields** only on the new note's side. The reverse direction (who extended me) is seen through backlinks. Writing the fields on both sides makes them drift apart easily. The explanatory sentence, per section 2, also gets one line in the other note.
- For each relation put in a field, write one line in the body's "관계" section (or "다른 노트와의 관계" in a deep-note) on **what is the same and what is different**. A field without an explanation is not allowed.

## 2. Updating together

When you add one new note, check the following. Skip rows that do not apply.

| What is new | Notes to update together | What to update |
|---|---|---|
| Paper note | `00-survey.md` of the same topic | Summarized-notes line, taxonomy table, reading-order table (status), comparison table |
| Paper note | Dataset notes and index | The `dataset-note` section 5 checklist |
| Paper note | Notes put in `related`/`builds_on` | One line in the other note's "관계" section ("다른 노트와의 관계" if the other note is a deep note) |
| Paper note | Inbox note | If you wrote a deep note, `deep: [[…]]` and `status` |
| Dataset note | Dataset index | Add a row |
| Product | Product list, survey section 5 | Row in the summary table, per-product section |

When everything is done, report the **newly created files** and the **changed files** as separate lists.

## 3. Before changing

- When changing an existing note, show the parts that will change first and get confirmation (a few lines before/after).
- Make changes reversible: if the vault is a git repository, split the changes into separate commits; otherwise copy the files before changing them into `.backup/YYYY-MM-DD/`.
- Do not edit source quote blocks (`> [!quote]-`) or fields written by a person (`## 내 메모`, `summary_by: me`).
- If you see conflict files from a sync tool (`.sync-conflict`, `(conflicted copy)`, etc.), do not edit them; report them.

## 4. Checking

Occasionally check that the relations are correct. If Obsidian has Dataview:

````markdown
```dataview
TABLE builds_on, compares_with, datasets
FROM #paper
WHERE !datasets
```
````

- Look for paper notes with an empty datasets field, dataset notes not linked from any note, and paper notes missing from the survey's reading-order table.
- For broken wikilinks (when a file was renamed), do not fix the link; report it first. Reverting the file name may be the right fix.
