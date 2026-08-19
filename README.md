# Sketchy Stock Analysis

A [Claude Skill](https://code.claude.com/docs/en/skills) that researches an Indian (NSE/BSE)
listed company and hands back a **filled-in stock analysis checklist as an Excel workbook**,
in a fixed template.

You say:

> research ADF Foods using the sketchy stock checklist

Claude finds the ticker, pulls the financials off Screener.in, computes every derived ratio,
writes a one-line verdict next to each number, drafts a short narrative thesis, fills it all
into `assets/template.xlsx` without disturbing the formatting, and gives you the workbook.

> [!NOTE]
> Output is research and decision-support only — **not investment advice**. Every number
> should be checked against the source filings before you act on it.

---

## Table of contents

- [What it actually does](#what-it-actually-does)
- [What's in the checklist](#whats-in-the-checklist)
- [The output workbook](#the-output-workbook)
- [How it works under the hood](#how-it-works-under-the-hood)
- [Repository layout](#repository-layout)
- [Requirements](#requirements)
- [Installation](#installation)
  - [1. Claude Code — personal (all your projects)](#1-claude-code--personal-all-your-projects)
  - [2. Claude Code — project-scoped](#2-claude-code--project-scoped)
  - [3. Claude apps (claude.ai / Desktop)](#3-claude-apps-claudeai--desktop)
  - [4. Cowork, cloud sessions, and routines](#4-cowork-cloud-sessions-and-routines)
  - [5. Claude Agent SDK / Skills API](#5-claude-agent-sdk--skills-api)
  - [6. Standalone — no Claude at all](#6-standalone--no-claude-at-all)
- [Using the skill](#using-the-skill)
- [Using the filler script directly](#using-the-filler-script-directly)
- [Customizing it](#customizing-it)
- [Limitations](#limitations)
- [Uninstalling](#uninstalling)

---

## What it actually does

When the skill triggers, Claude runs a six-step workflow defined in
[`SKILL.md`](skills/sketchy-stock-analysis/SKILL.md):

1. **Identify the stock.** Resolves the company name you gave it to an NSE/BSE ticker
   (web-searching `COMPANY NAME screener.in` when unsure), and confirms the company name on
   the page matches what you asked for.
2. **Gather the data.** Reads [`references/field-reference.md`](skills/sketchy-stock-analysis/references/field-reference.md)
   for the sourcing rules, then fetches the Screener.in company page — `/consolidated/`
   first, falling back to standalone — and pulls the raw figures. Tickertape and Finology
   Ticker fill in only what Screener doesn't expose (sector P/E, market P/E).
3. **Compute the ratios.** PEG, Debt:Equity, cash-to-debt, cash/share beyond debt,
   Capex/CFO, return on cash, FCF/share. Claude does this arithmetic itself rather than
   leaving live formulas in the sheet, so the workbook is a static snapshot.
4. **Write the inferences and the Story.** Each parameter gets a short verdict against a
   rule of thumb (PEG < 1, D/E < 0.5, return on cash 10–20%, and so on) — a judgment, not a
   restatement of the number. Then a 2–5 sentence narrative pitch: what the company does,
   its growth category, the valuation call, balance-sheet safety, cash quality, key risk.
5. **Fill the template.** Assembles a values JSON and runs
   [`scripts/fill_sheet.py`](skills/sketchy-stock-analysis/scripts/fill_sheet.py), which writes
   only into the Data and Inference columns of the bundled template.
6. **Verify and deliver.** Reopens the saved file, sanity-checks the derived ratios for
   internal consistency (PEG ≈ P/E ÷ growth, FCF ≈ CFO − Capex), and hands you the workbook
   with a one-line headline verdict.

Anything genuinely unavailable is marked **"Not available"** rather than guessed at.

## What's in the checklist

28 parameters across five sections, plus three free slots and a narrative.

### General storybuilding
| Parameter | Notes |
|---|---|
| Size | Market cap in ₹ Cr, classified **Large ≥ ₹20,000 Cr · Mid ₹5,000–20,000 Cr · Small < ₹5,000 Cr**. These fixed thresholds are applied by the skill — a source's own "large/mid/small" label is deliberately ignored. |
| Growth Category | One of six: Slow grower (<8% EPS CAGR) · Stalwart (~8–12%) · Fast grower (>12–20%+) · Cyclical · Turnaround · Asset play. |
| Business | 1–3 sentences on what the company does and how it earns. |

### Earnings
| Parameter | Formula / source | Rule of thumb |
|---|---|---|
| Market P/E | Nifty 50 / Sensex P/E | context |
| Company P/E | Screener "Stock P/E" | vs market and sector |
| Sector P/E | Tickertape sector page or Screener peer median | context |
| Earnings growth | PAT CAGR %, prefer 5-yr | — |
| P/E : Earnings growth | `company_pe ÷ earnings_growth%` | **should be < 1** |
| PEG | same ratio, 2 dp | <1 attractive · ~1 fair · >1 expensive |
| Net profit margin | net profit ÷ revenue | vs sector; rising is good |

### Debt
| Parameter | Formula / source | Rule of thumb |
|---|---|---|
| Long term debt | Balance sheet borrowings (non-current) | — |
| Equity | Equity capital + reserves / net worth | — |
| Debt : Equity | `long_term_debt ÷ equity` | **< 0.5 comfortable · < 1 acceptable · > 1 risky** |
| Kind of debt | Funded (bonds/long-term) vs bank/working-capital | callable debt is riskier |

### Cash position
| Parameter | Formula / source | Rule of thumb |
|---|---|---|
| Share buyback? | Recent buybacks, "Yes (FY__)" / "No" | signals management sees value |
| Shares outstanding | in Cr. | `market_cap ÷ price` sanity-checks it |
| Cash & cash eq. | balance sheet, ₹ Cr | — |
| Cash : Long term debt | `cash ÷ long_term_debt` | **> 1 → very unlikely to go bankrupt** |
| Cash/share beyond debt | `(cash − long_term_debt) ÷ shares_outstanding` | a virtual floor under the price |
| Share price | current market price, ₹ | — |
| (Cash/share) / price | as a % | **> 15% is a good sign** |

### Cash flows
| Parameter | Formula / source | Rule of thumb |
|---|---|---|
| Free cash flow | `CFO − Capex`, ₹ Cr | — |
| FCF / share | `fcf ÷ shares_outstanding` | — |
| FCF growth | multi-year trend | note volatility |
| Cap Ex | cash flow from investing, as a positive spend | — |
| Cash flow from operations | ₹ Cr | — |
| Cap.Ex / CFO | `capex ÷ cfo` | lower is better; **> 1 = cash-hungry** |
| Return on Cash | `fcf_per_share ÷ share_price` | **should be 10%–20%** |

### Extra parameters + Story
Three free rows (`extra_1..3`) with custom labels for anything material to *that* company —
ROCE, ROE, promoter holding and pledging, dividend yield, working-capital days, contingent
liabilities. Then the **Story** block: the narrative thesis.

Full sourcing rules and formulas live in
[`references/field-reference.md`](skills/sketchy-stock-analysis/references/field-reference.md).

## The output workbook

A single sheet named `Template`, saved as `<Company_Name>_Sketchy_Stock_Checklist.xlsx`.

Four columns: **A Parameter · B Info · C Data · D Inference**, with a three-row header
(date of study, sector, company) and merged section banners. The filler script writes *only*
into C, D, the three header cells, the Story block, and column A for the three extra rows —
so all formatting, column widths, merged ranges, section headers, and the Info hints survive
untouched.

## How it works under the hood

The skill uses progressive disclosure, so it costs almost nothing until it's actually used:

| Layer | Loaded when | Contents |
|---|---|---|
| `SKILL.md` frontmatter | always, at session start | ~90 words — just enough for Claude to know when the skill applies |
| `SKILL.md` body | skill triggers | the 6-step workflow |
| `references/field-reference.md` | step 2, on demand | ~100 lines of sourcing rules, formulas, thresholds |
| `scripts/fill_sheet.py` | step 5 | deterministic Excel writing — no LLM in the loop |

Splitting the reference material out of the workflow keeps the always-loaded footprint tiny,
and putting the spreadsheet writing in a script rather than asking the model to emit XLSX
means the formatting is exactly preserved every time.

## Repository layout

```
sketchy-stock-analysis/                # repo root
├── README.md                          # you are here
├── CLAUDE.md                          # notes for Claude Code working on this repo
└── skills/
    └── sketchy-stock-analysis/        # ← the skill (this is what you install)
        ├── SKILL.md                   # entry point: frontmatter trigger + workflow
        ├── references/
        │   └── field-reference.md     # sourcing, formulas, inference rules
        ├── scripts/
        │   └── fill_sheet.py          # values JSON → filled workbook
        ├── assets/
        │   └── template.xlsx          # the blank checklist template
        └── .gitignore                 # ignores generated outputs and values*.json
```

**`skills/sketchy-stock-analysis/` is the skill** — that folder is what goes into a skills
directory or gets zipped. Everything above it is repo scaffolding and is not shipped.

Its name is load-bearing: for personal and project skills the slash command comes from the
directory name, so renaming it to anything else changes the command to match.

## Requirements

- **Python 3** with **openpyxl** — the only dependency, used by the filler script.
  ```bash
  pip install openpyxl
  ```
  (Add `--break-system-packages` on a PEP-668 managed Python if pip refuses.)
- **Web access** for the research step — built in for Claude Code; on claude.ai the skill
  needs web search and code execution enabled to fetch data and run the script.

---

## Installation

Pick whichever matches where you use Claude. Method 1 is the common case.

### 1. Claude Code — personal (all your projects)

Skills live at `~/.claude/skills/<skill-name>/SKILL.md`. **The command name comes from the
directory name**, so the folder must be called `sketchy-stock-analysis` to get
`/sketchy-stock-analysis`.

**Symlink (recommended)** — keeps the skill on a git checkout, so `git pull` updates it:

```bash
git clone https://github.com/sketchypuff/sketchy-stock-analysis.git ~/src/sketchy-stock-analysis
```

```bash
ln -s ~/src/sketchy-stock-analysis/skills/sketchy-stock-analysis ~/.claude/skills/sketchy-stock-analysis
```

Claude Code follows symlinks in the personal and project skills locations and reads
`SKILL.md` from the target directory.

**Or just copy it:**

```bash
cp -R ~/src/sketchy-stock-analysis/skills/sketchy-stock-analysis ~/.claude/skills/sketchy-stock-analysis
```

Claude Code watches the skills directories, so the skill shows up in the current session
without a restart. (If `~/.claude/skills/` didn't exist when the session started, restart
once so the new directory gets watched.) Confirm it loaded with `/skills`.

### 2. Claude Code — project-scoped

To make it available only inside one repo — and to everyone who clones that repo — put it at
`.claude/skills/<skill-name>/SKILL.md` and commit it:

```bash
mkdir -p .claude/skills && cp -R ~/src/sketchy-stock-analysis/skills/sketchy-stock-analysis .claude/skills/sketchy-stock-analysis
```

Project skills load from `.claude/skills/` in your starting directory and every parent up to
the repo root. If a personal and a project skill share a name, **the personal one wins**.

### 3. Claude apps (claude.ai / Desktop)

Package the skill folder as a zip and upload it in your skills settings on claude.ai, or via
**Customize** in the Claude Desktop sidebar:

```bash
cd ~/src/sketchy-stock-analysis/skills && zip -r ../sketchy-stock-analysis.zip sketchy-stock-analysis
```

Uploads accept a narrower frontmatter spec than Claude Code does — only `name`,
`description`, `license`, `compatibility`, `metadata`, and `allowed-tools`. This skill uses
just `name` and `description`, so it packages cleanly. Anthropic's
[`package_skill.py`](https://github.com/anthropics/skills) will validate and zip it for you
if you'd rather not do it by hand.

### 4. Cowork, cloud sessions, and routines

These **do not read `~/.claude/skills/` on your machine** — they load the skills enabled for
your claude.ai account, so install it via [method 3](#3-claude-apps-claudeai--desktop) to use
it there. Cloud sessions additionally load project skills committed to the cloned
repository's `.claude/skills/`, so [method 2](#2-claude-code--project-scoped) works for those
too.

### 5. Claude Agent SDK / Skills API

Custom skills can be uploaded through the Skills API and referenced from the Messages API's
`container.skills` parameter alongside the code execution tool. Skills require code
execution to be enabled — which this one needs anyway, to run the filler script. See the
[Skills API docs](https://platform.claude.com/docs/en/api/skills/create-skill).

### 6. Standalone — no Claude at all

The template and filler script are plain files. Clone the repo, write a values JSON by hand,
and run the script — see [below](#using-the-filler-script-directly). You lose the automated
research, but the workbook generation works on its own.

---

## Using the skill

Once installed, either let Claude trigger it or invoke it explicitly.

**Natural language** — the frontmatter description makes Claude reach for it on prompts like:

```
research ADF Foods using the sketchy stock checklist
run the checklist on Tata Elxsi
analyze Deepak Nitrite's stock for me
evaluate CAMS — I care about ROCE and promoter pledging
```

**Explicit** — in Claude Code, type the slash command:

```
/sketchy-stock-analysis ADF Foods
```

That last natural-language example shows a useful trick: name the extra metrics you care
about and they land in the three `extra_1..3` rows with proper labels.

You'll get back the `.xlsx` plus a one-line headline verdict. Expect it to take a minute or
two — it's fetching several pages and doing real arithmetic.

## Using the filler script directly

```bash
python3 scripts/fill_sheet.py values.json [output.xlsx]
```

With no output path it writes `<Company_Name>_Sketchy_Stock_Checklist.xlsx` into the current
directory. Running it with no arguments prints the full schema docstring.

Every key is optional — anything missing is simply left blank. Each parameter is an object
with `data` (number or string) and `inference` (the verdict text); the three `extra_*` rows
also take a `label` that overwrites column A.

```json
{
  "date_of_study": "19 Aug 2026",
  "sector_name": "FMCG - Packaged Foods",
  "company_name": "ADF Foods Ltd",

  "size":                  {"data": "₹3,200 Cr (Small-cap)", "inference": "Small-cap — faster growth potential, higher risk."},
  "growth_category":       {"data": "Fast grower", "inference": "18% profit CAGR over 5 years."},
  "business":              {"data": "...", "inference": "..."},

  "market_pe":             {"data": 22.4, "inference": "..."},
  "company_pe":            {"data": 24.5, "inference": "Slight premium to the market."},
  "sector_pe":             {"data": 31.0, "inference": "Below sector median."},
  "earnings_growth":       {"data": "18% (5-yr CAGR)", "inference": "..."},
  "pe_earnings_growth":    {"data": 0.82, "inference": "Below 1 — passes."},
  "peg":                   {"data": 0.82, "inference": "Reasonably priced vs growth."},
  "net_margin":            {"data": "12.4%", "inference": "..."},

  "long_term_debt":        {"data": 45, "inference": "..."},
  "equity":                {"data": 780, "inference": "..."},
  "debt_equity":           {"data": 0.06, "inference": "Well under 0.5 — comfortable."},
  "kind_of_debt":          {"data": "Negligible; working-capital lines only.", "inference": "..."},

  "share_buyback":         {"data": "No", "inference": "..."},
  "shares_outstanding":    {"data": 22.0, "inference": "..."},
  "cash_and_eq":           {"data": 310, "inference": "..."},
  "cash_to_ltdebt":        {"data": 6.9, "inference": "Cash far exceeds debt — net cash."},
  "cash_share_beyond_debt":{"data": 12.05, "inference": "..."},
  "share_price":           {"data": 145.0, "inference": "..."},
  "cash_share_to_price":   {"data": "8.3%", "inference": "Below the 15% mark."},

  "fcf":                   {"data": 88, "inference": "..."},
  "fcf_per_share":         {"data": 4.0, "inference": "..."},
  "fcf_growth":            {"data": "...", "inference": "..."},
  "capex":                 {"data": 32, "inference": "..."},
  "cfo":                   {"data": 120, "inference": "..."},
  "capex_to_cfo":          {"data": 0.27, "inference": "Light on capex — most operating cash is free."},
  "return_on_cash":        {"data": "2.8%", "inference": "Below the 10–20% band."},

  "extra_1":               {"data": "62%", "inference": "Stable, no pledging.", "label": "Promoter holding"},
  "extra_2":               {"data": "...", "inference": "...", "label": "ROCE"},
  "extra_3":               {"data": "...", "inference": "...", "label": "Dividend yield"},

  "story": "Free-text narrative for the Story block."
}
```

Each key maps to a fixed row in the template. If you rearrange the template, update the `ROW`
dict at the top of [`fill_sheet.py`](skills/sketchy-stock-analysis/scripts/fill_sheet.py) to match.

## Customizing it

- **Different thresholds.** The rules of thumb live in prose in
  [`field-reference.md`](skills/sketchy-stock-analysis/references/field-reference.md) — edit them
  there and the inferences follow.
- **Different template.** Replace `assets/template.xlsx` and update the `ROW` map in
  `fill_sheet.py`. Nothing else hardcodes the layout.
- **More parameters.** Three extra rows exist already. Beyond that, add rows to the template
  and corresponding `ROW` entries.
- **Other markets.** The structure is market-agnostic; the units (₹ / ₹ Crore), the market-cap
  thresholds, and the data sources are not. `SKILL.md` already tells Claude to adjust units
  and sources for US and other markets and to flag that it's done so, since the template's
  Info hints assume Indian conventions.

## Limitations

- **Indian equities by default.** Screener.in, Tickertape, and Finology are the sources, and
  ₹ Crore is the unit.
- **Static snapshot.** The workbook holds computed values, not live formulas — it's accurate
  as of the date of study and won't update.
- **Only as good as the sources.** Screener figures can lag filings, be restated, or differ
  between consolidated and standalone. Sector and market P/E in particular vary a lot by
  provider. Verify before relying on any of it.
- **Not a screener.** It analyzes one company at a time.
- **Not advice.** No buy/sell call is produced by design. The Story is a first-pass thesis to
  argue with, not a conclusion.

## Uninstalling

- **Personal or project skill** — delete the directory (or symlink):
  ```bash
  rm ~/.claude/skills/sketchy-stock-analysis
  ```
  Claude Code drops it from `/skills` in the current session.
- **claude.ai / Desktop** — turn the skill off in the same place you enabled it.

---

*Built from Yash's stock picking journey. Research tooling, not financial advice — and
definitely not a substitute for reading the annual report.*
