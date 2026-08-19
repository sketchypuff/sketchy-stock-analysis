# Field reference — sourcing, formulas, and inference rules

All monetary values are in ₹ Crore unless the parameter says "per share" or "(in Rs.)".
Primary source: **Screener.in** (`https://www.screener.in/company/TICKER/consolidated/`,
fall back to the standalone page without `/consolidated/` if consolidated is empty).
Supplement with **Tickertape** and **Finology Ticker** for the few fields Screener
does not expose (sector P/E, market P/E). Use the *consolidated* numbers when available.

Find the NSE/BSE ticker first (e.g. ADF Foods → `ADFFOODS`). If unsure, web-search
"COMPANY NAME screener.in" and confirm the company name on the page matches.

## Header
| Cell field | How to fill |
|---|---|
| `date_of_study` | Today's date. |
| `sector_name` | The company's sector/industry (Screener shows it near the top). |
| `company_name` | Full registered name, e.g. "ADF Foods Ltd". |

## Parameters

### General storybuilding
- **size** — Market cap in ₹ Cr, then classify by SEBI/NSE convention:
  **Large-cap ≥ ₹20,000 Cr**, **Mid-cap ₹5,000–20,000 Cr**, **Small-cap < ₹5,000 Cr**.
  Do NOT trust a source's own "large/mid/small" label — apply these thresholds yourself.
  Data = "₹X,XXX Cr (Small-cap)". Inference = what the size implies (small-caps can grow
  faster but are riskier; large-caps are steadier).
- **growth_category** — Assign one of six growth categories using earnings growth
  and business context: **Slow grower** (<8% EPS CAGR, often large mature payers),
  **Stalwart** (~8–12%), **Fast grower** (>12–20%+, the multibaggers), **Cyclical**
  (earnings swing with the economy — autos, metals, airlines), **Turnaround** (recovering
  from losses), **Asset play** (hidden asset value). Data = the category; Inference = why.
- **business** — 1–3 sentence plain description of what the company does and how it earns.

### Earnings
- **market_pe** — Current P/E of the broad market (Nifty 50 or Sensex). Web-search
  "Nifty PE ratio today" / Tickertape. Data = the number.
- **company_pe** — Screener "Stock P/E". 
- **sector_pe** — Sector/industry P/E. Tickertape sector page or Screener peer median.
- **earnings_growth** — Profit (PAT) CAGR %. Prefer 5-yr; note 3-yr and TTM too if they
  differ a lot. Screener's "Compounded Profit Growth" table. Data = "X% (5-yr CAGR)".
- **pe_earnings_growth** — `company_pe ÷ earnings_growth%`. **Should be < 1** for a
  reasonably priced stock (this is the PEG idea). Inference states pass/fail.
- **peg** — Same ratio, formally the PEG (P/E ÷ growth). Report to 2 decimals.
  <1 attractive, ~1 fair, >1 expensive.
- **net_margin** — Net profit ÷ revenue, %. Screener "Net Profit" ÷ "Sales", or the
  ratios line. Inference: compare to sector norm; rising margin is good.

### Debt
- **long_term_debt** — Long-term borrowings, ₹ Cr (Balance Sheet → Borrowings; use
  non-current portion if split).
- **equity** — Total shareholders' equity / net worth, ₹ Cr (Screener "Equity Capital +
  Reserves" or the Net Worth figure).
- **debt_equity** — `long_term_debt ÷ equity` (or use Screener's Debt/Equity).
  **Rule of thumb: < 0.5 comfortable, < 1 acceptable, > 1 risky.** Lower means the
  company is unlikely to go bankrupt in hard times.
- **kind_of_debt** — Note whether debt is funded (bonds/long-term loans, cannot be
  called immediately) vs bank/working-capital (callable). Callable debt is riskier.
  If negligible debt, say so.

### Cash position
- **share_buyback** — Has the company done buybacks recently? "Yes (FY__)" / "No".
  Buybacks signal management thinks the stock is undervalued.
- **shares_outstanding** — Number of equity shares in Crore. Source: Finology Ticker /
  Screener. (`market_cap ÷ price` is a sanity check.)
- **cash_and_eq** — Cash & cash equivalents + liquid investments, ₹ Cr (Balance Sheet).
- **cash_to_ltdebt** — `cash_and_eq ÷ long_term_debt`. **> 1 means cash exceeds debt →
  very unlikely to go bankrupt.** If debt ≈ 0, note "net cash".
- **cash_share_beyond_debt** — `(cash_and_eq − long_term_debt) ÷ shares_outstanding`,
  in ₹/share. This is the per-share net cash — a virtual floor/discount on the price.
- **share_price** — Current market price, ₹.
- **cash_share_to_price** — `cash_share_beyond_debt ÷ share_price`, as a %.
  **> 15% is a good sign** (large cash cushion relative to price).

### Cash flows
- **fcf** — Free cash flow = CFO − Capex, ₹ Cr (TTM or latest FY). Screener/Tickertape.
- **fcf_per_share** — `fcf ÷ shares_outstanding`, ₹.
- **fcf_growth** — FCF growth trend, % (multi-year if available). Note volatility.
- **capex** — Capital expenditure, ₹ Cr (Cash Flow from Investing → purchase of fixed
  assets/PP&E). Report as a positive spend figure.
- **cfo** — Cash flow from operations, ₹ Cr.
- **capex_to_cfo** — `capex ÷ cfo`. Lower is better (less of operating cash consumed by
  capex → more free cash). >1 means capex exceeds operating cash (cash-hungry).
- **return_on_cash** — `fcf_per_share ÷ share_price`, %. **Should be 10%–20%.** Below
  10% is weak; a healthy band signals the price is well-supported by cash generation.

### Extra parameters (optional)
Use `extra_1..3` for anything material to *this* company — ROCE, ROE, promoter holding
& pledging, dividend yield, sales growth, working-capital days, contingent liabilities,
etc. Set a `label` for each so column A names the parameter.

## Story
2–5 sentence narrative synthesizing the above into a quick investment pitch:
what the company does, why it's in its growth category, the valuation call (cheap/fair/
expensive vs growth), balance-sheet safety (debt vs cash), cash generation quality, and
the key risk. This is a first-pass thesis for the user to refine — not a buy/sell call.

## Inference tone
Each inference is a short verdict, not a restatement of the number: e.g. for PEG 0.8 →
"Below 1 — reasonably priced relative to its growth." Flag anything that fails a rule of
thumb. Keep them factual; this is decision-support, not a recommendation. When a figure
is unavailable, write "Not available" in Data rather than guessing.
