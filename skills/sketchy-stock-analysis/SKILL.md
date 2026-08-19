---
name: sketchy-stock-analysis
description: >-
  Research an Indian (NSE/BSE) stock and produce a filled stock investing
  checklist as an Excel file in the user's exact template. Use whenever the user
  wants to analyze, research, evaluate, or "run the checklist" on a stock or
  company (e.g. "research ADF Foods", "do the checklist for Tata Elxsi",
  "analyze a company's stock"). Gathers valuation, earnings, debt, cash-position
  and cash-flow data from Screener.in (with Tickertape/Finology fallback),
  computes the derived ratios, writes an inference verdict for each parameter,
  drafts the Story, and outputs the workbook.
---

# Sketchy Stock Analysis

Turn a stock name into a filled-in stock checklist workbook that matches the
user's template exactly. Default market is **Indian (NSE/BSE)**; values in ₹ / ₹ Crore.

## Workflow

1. **Identify the stock.** Get the company name from the user's request and find its
   NSE/BSE ticker (web-search "COMPANY NAME screener.in" if unsure). Confirm the page's
   company name matches what the user asked for.

2. **Gather the data.** Read `references/field-reference.md` in this skill folder — it lists every
   parameter, where to source it, and the exact formula for each derived field. Fetch
   the Screener.in company page (`/consolidated/` first) and pull the raw figures.
   Supplement with Tickertape / Finology Ticker only for what Screener lacks (sector
   P/E, market P/E). Do the arithmetic for the computed ratios yourself — don't leave
   them for the spreadsheet. If a figure genuinely can't be found, mark it
   "Not available" rather than guessing.

3. **Write inferences + Story.** For each parameter write a short verdict (see the
   inference rules and rules-of-thumb in `references/field-reference.md` — e.g. PEG < 1 = reasonably
   priced, Debt/Equity < 0.5 = comfortable, cash-return in the 10–20% band, etc.).
   Then draft the Story: a 2–5 sentence quick narrative pitch synthesizing the
   thesis and the key risk. Keep everything factual and decision-support only — never a
   buy/sell recommendation, and remind the user this is research, not financial advice.

4. **Build the values JSON.** Assemble everything into a JSON matching the schema
   documented at the top of `scripts/fill_sheet.py` (keys like `company_pe`, `debt_equity`,
   each `{"data": ..., "inference": ...}`, plus `date_of_study`, `sector_name`,
   `company_name`, and `story`). Use today's date for `date_of_study`.

5. **Fill the template.** Run:
   ```
   python3 scripts/fill_sheet.py values.json
   ```
   This loads the bundled blank template (`assets/template.xlsx`), writes only the Data
   (C), Inference (D), header, and Story cells — preserving all formatting, section
   headers, and the Info column — and saves `CompanyName_Sketchy_Stock_Checklist.xlsx`.
   (`pip install openpyxl --break-system-packages` if the import fails.)

6. **Verify, then deliver.** Reopen the saved file, confirm the key cells are populated
   and the derived ratios are internally consistent (e.g. PEG ≈ company_pe ÷ growth;
   FCF ≈ CFO − Capex; cash_share_to_price uses the right price). Then deliver the file
   to the user with SendUserFile and a one-line summary of the headline verdict.

## Notes
- Classify market-cap **size** with fixed NSE thresholds (Large ≥ ₹20,000 Cr, Mid
  ₹5,000–20,000 Cr, Small < ₹5,000 Cr) — never inherit a source's own size label.
- If the user gives extra parameters they care about, put them in `extra_1..3` with a
  `label`.
- For US or other markets, keep the same structure but adjust units ($ / M-B) and
  sources; say so in the output since the template's Info hints assume Indian conventions.
