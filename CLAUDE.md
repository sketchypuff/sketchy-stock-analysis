# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

Not an application — it packages a **single Claude Skill** for distribution. There is no
build, no test suite, no linter, and no CI. Don't go looking for them.

The skill researches an Indian (NSE/BSE) stock and emits a filled Excel checklist.
`README.md` at the root is the full user-facing documentation and is the canonical doc —
keep it in sync when behavior changes.

## Layout

```
sketchy-stock-analysis/              # repo root — scaffolding, never shipped
├── README.md                        # all user-facing documentation
├── CLAUDE.md
└── skills/
    └── sketchy-stock-analysis/      # ← THE SKILL (the distributable unit)
```

`skills/sketchy-stock-analysis/` is what gets symlinked into `~/.claude/skills/`, committed
to a project's `.claude/skills/`, or zipped for claude.ai. Repo-level files stay outside it
deliberately, so they don't ship with the skill.

**The leaf directory name is load-bearing and must stay `sketchy-stock-analysis`.** For
personal and project skills the slash command derives from the directory name — frontmatter
`name:` is only a display label. Renaming that directory silently changes the command.
The `skills/` parent exists to disambiguate it from the identically-named repo root, and
matches the plugin layout (`<plugin>/skills/<skill-name>/SKILL.md`) should this ever be
published as a plugin.

## Architecture: progressive disclosure

Four layers, each loaded later than the last. Preserve this split — it's why the skill costs
almost nothing until used.

| Layer | Loads when | Role |
|---|---|---|
| `SKILL.md` frontmatter | session start | trigger description only (~90 words) |
| `SKILL.md` body | skill fires | the 6-step workflow |
| `references/field-reference.md` | step 2, on demand | sourcing rules, formulas, thresholds (~100 lines) |
| `scripts/fill_sheet.py` | step 5 | deterministic Excel writing, no LLM in the loop |

Research prose belongs in `field-reference.md`, not `SKILL.md`. Spreadsheet writing belongs
in the script — never have the model emit XLSX directly, or the template formatting is lost.

## The four-way parameter contract

**This is the thing that requires reading multiple files.** Every checklist parameter exists
in four places simultaneously. Adding, removing, or renaming one means touching all four, or
the skill silently writes to the wrong row:

1. `assets/template.xlsx` — the label in column A and its **row number**
2. `scripts/fill_sheet.py` → the `ROW` dict — maps JSON key → that row number
3. `scripts/fill_sheet.py` → the schema docstring at the top of the file
4. `references/field-reference.md` — sourcing, formula, and inference rule for the parameter

The `ROW` dict is the single source of truth for placement. Cell conventions in the
`Template` sheet:

- column **C** = Data, column **D** = Inference
- `B2` / `B3` / `B4` = date of study / sector / company
- `A51` = Story block
- rows 46–48 = `extra_1..3`; these also accept a `label` that overwrites column A

## How `fill_sheet.py` works

Loads the bundled template, mutates an in-memory copy, saves to a **new** file. The template
itself is never modified — verified by hash, and this must stay true, since it's reused for
every company.

It writes *only* into C, D, the three header cells, `A51`, and column A for rows 46–48.
Everything else — merged ranges, column widths, section banners, the Info column hints —
is inherited untouched. Every JSON key is optional; missing keys leave cells blank.

The template path resolves relative to the script's own location, so it works from any cwd.

## Commands

```bash
python3 scripts/fill_sheet.py values.json [output.xlsx]
```

Run from inside `skills/sketchy-stock-analysis/`. With no output path it writes
`<Company_Name>_Sketchy_Stock_Checklist.xlsx` to the cwd. With **no arguments it prints the
full JSON schema docstring** — the fastest way to see the current key list.

Only dependency:

```bash
pip install openpyxl
```

Add `--break-system-packages` on a PEP-668 managed Python. Verified working on Python 3.9.

Install for local testing (symlink so `git pull` updates it; Claude Code follows symlinks in
the skills directory and hot-reloads `SKILL.md` edits without a restart):

```bash
ln -s "$PWD/skills/sketchy-stock-analysis" ~/.claude/skills/sketchy-stock-analysis
```

Package for claude.ai upload (zip from inside `skills/` so the skill folder is at the
archive's top level, without the repo scaffolding):

```bash
cd skills && zip -r ../sketchy-stock-analysis.zip sketchy-stock-analysis
```

## Verifying a change

There are no tests. To check a change to the script or template, run the filler with a
sample JSON and read the cells back:

```bash
python3 -c "import openpyxl; ws=openpyxl.load_workbook('out.xlsx')['Template']; print([(c, ws[c].value) for c in ['B4','C8','A9','C18','A46','A51']])"
```

Confirm the template's own hash is unchanged afterward. Note that editing `template.xlsx`
through openpyxl **preserves** the `creator` and `created` docProps, so those fields reflect
original authorship rather than your edit.

## Frontmatter constraint

claude.ai uploads and the Skills API accept a narrower spec than Claude Code: only `name`,
`description`, `license`, `compatibility`, `metadata`, `allowed-tools`. Any other field makes
packaging or upload **fail with a hard error**. This skill uses only `name` and `description`
— keep it that way unless you've checked the field is allowed.

## Domain rules that must not drift

These are deliberate decisions encoded across `SKILL.md` and `field-reference.md`:

- **Market-cap thresholds are fixed** — Large ≥ ₹20,000 Cr, Mid ₹5,000–20,000 Cr, Small
  < ₹5,000 Cr. A source's own "large/mid/small" label is explicitly ignored.
- **Ratios are computed during research, not left as live spreadsheet formulas.** The output
  is a static snapshot as of the date of study.
- **Unavailable figures are marked "Not available"** — never estimated or guessed.
- **No buy/sell recommendation is ever produced.** The Story is a first-pass thesis; output
  is research and decision-support only.
- Screener.in is primary (`/consolidated/` first, standalone as fallback); Tickertape and
  Finology fill in only sector P/E and market P/E.
- Inferences are verdicts against a rule of thumb, not restatements of the number.

Defaults are Indian equities in ₹ / ₹ Crore. `SKILL.md` instructs adapting units and sources
for other markets *and* flagging that it did so, because the template's Info hints assume
Indian conventions.
