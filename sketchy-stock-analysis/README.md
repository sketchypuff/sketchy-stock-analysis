# Sketchy Stock Analysis — Claude Skill

A [Claude](https://claude.ai) skill that researches an Indian (NSE/BSE) stock and produces a
filled **stock investing checklist** as an Excel file, using a fixed template.

Ask Claude something like *"research ADF Foods using the sketchy stock checklist"* or
*"run the checklist on Tata Elxsi"*, and the skill will:

1. Find the stock's NSE/BSE ticker.
2. Pull financials from [Screener.in](https://www.screener.in) (supplementing with
   Tickertape / Finology for market and sector P/E).
3. Compute every derived ratio — PEG, Debt:Equity, cash/share beyond debt, return on
   cash, capex/CFO, and more.
4. Write a short verdict in the **Inference** column for each parameter against a set
   of investing rules of thumb, and draft a narrative **Story** (a quick pitch).
5. Fill it all into the exact Excel template, preserving formatting, and hand back the
   workbook.

> **Note:** Output is research / decision-support only — not investment advice.

## What's in here

| Path | Purpose |
|---|---|
| `SKILL.md` | Skill entry point — trigger description + step-by-step workflow. |
| `references/field-reference.md` | Where each parameter is sourced, the exact formula for every derived field, and the inference rules of thumb. |
| `scripts/fill_sheet.py` | Fills the template from a JSON of researched values, preserving all formatting. Run: `python3 scripts/fill_sheet.py values.json`. |
| `assets/template.xlsx` | The blank stock checklist template that outputs are built from. |

## Using it as a Claude skill

Package the folder into a `.skill` file (a zip) and install it in the Claude app, or use
it directly in Claude Code by placing the folder under your skills directory.

```bash
# Package into an installable .skill (zip) file
cd .. && zip -r sketchy-stock-analysis.skill sketchy-stock-analysis
```

## Scope

Built for Indian (NSE/BSE) equities — values in ₹ / ₹ Crore. Market-cap size is
classified with fixed NSE thresholds (Large ≥ ₹20,000 Cr, Mid ₹5,000–20,000 Cr,
Small < ₹5,000 Cr). The same structure can be adapted to other markets by swapping units
and sources.
