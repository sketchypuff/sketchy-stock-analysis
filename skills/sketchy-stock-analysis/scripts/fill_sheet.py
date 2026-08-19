#!/usr/bin/env python3
"""
Fill the Sketchy Stock Analysis checklist template from a JSON of researched values.

Usage:
    python3 fill_sheet.py <values.json> [output.xlsx]

The template's formatting, merged cells, section headers and Info column are
preserved exactly -- we only write into the Data (C), Inference (D) columns,
the three header value cells, and the Story block.

values.json schema (all keys optional -- missing keys are left blank):
{
  "date_of_study": "13 Aug 2026",
  "sector_name": "FMCG - Packaged Foods",
  "company_name": "ADF Foods Ltd",

  // Each parameter is {"data": <value>, "inference": <text>}.
  // "data" may be a number or string; "inference" is the verdict text.
  "size":                 {"data": "...", "inference": "..."},
  "growth_category":      {"data": "...", "inference": "..."},
  "business":             {"data": "...", "inference": "..."},
  "market_pe":            {"data": "...", "inference": "..."},
  "company_pe":           {"data": "...", "inference": "..."},
  "sector_pe":            {"data": "...", "inference": "..."},
  "earnings_growth":      {"data": "...", "inference": "..."},
  "pe_earnings_growth":   {"data": "...", "inference": "..."},
  "peg":                  {"data": "...", "inference": "..."},
  "net_margin":           {"data": "...", "inference": "..."},
  "long_term_debt":       {"data": "...", "inference": "..."},
  "equity":               {"data": "...", "inference": "..."},
  "debt_equity":          {"data": "...", "inference": "..."},
  "kind_of_debt":         {"data": "...", "inference": "..."},
  "share_buyback":        {"data": "...", "inference": "..."},
  "shares_outstanding":   {"data": "...", "inference": "..."},
  "cash_and_eq":          {"data": "...", "inference": "..."},
  "cash_to_ltdebt":       {"data": "...", "inference": "..."},
  "cash_share_beyond_debt":{"data": "...","inference": "..."},
  "share_price":          {"data": "...", "inference": "..."},
  "cash_share_to_price":  {"data": "...", "inference": "..."},
  "fcf":                  {"data": "...", "inference": "..."},
  "fcf_per_share":        {"data": "...", "inference": "..."},
  "fcf_growth":           {"data": "...", "inference": "..."},
  "capex":                {"data": "...", "inference": "..."},
  "cfo":                  {"data": "...", "inference": "..."},
  "capex_to_cfo":         {"data": "...", "inference": "..."},
  "return_on_cash":       {"data": "...", "inference": "..."},
  "extra_1":              {"data": "...", "inference": "...", "label": "..."},
  "extra_2":              {"data": "...", "inference": "...", "label": "..."},
  "extra_3":              {"data": "...", "inference": "...", "label": "..."},

  "story": "Free-text narrative for the Story section."
}
"""
import json
import sys
import openpyxl

# Parameter key -> row number in the Template sheet.
# Data goes in column C, Inference in column D.
ROW = {
    "size": 8,
    "growth_category": 9,
    "business": 10,
    "market_pe": 13,
    "company_pe": 14,
    "sector_pe": 15,
    "earnings_growth": 16,
    "pe_earnings_growth": 17,
    "peg": 18,
    "net_margin": 19,
    "long_term_debt": 22,
    "equity": 23,
    "debt_equity": 24,
    "kind_of_debt": 25,
    "share_buyback": 28,
    "shares_outstanding": 29,
    "cash_and_eq": 30,
    "cash_to_ltdebt": 31,
    "cash_share_beyond_debt": 32,
    "share_price": 33,
    "cash_share_to_price": 34,
    "fcf": 37,
    "fcf_per_share": 38,
    "fcf_growth": 39,
    "capex": 40,
    "cfo": 41,
    "capex_to_cfo": 42,
    "return_on_cash": 43,
    "extra_1": 46,
    "extra_2": 47,
    "extra_3": 48,
}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    values_path = sys.argv[1]
    with open(values_path, "r", encoding="utf-8") as f:
        v = json.load(f)

    import os
    here = os.path.dirname(os.path.abspath(__file__))
    template = os.path.join(here, "..", "assets", "template.xlsx")

    wb = openpyxl.load_workbook(template)
    ws = wb["Template"]

    # Header value cells (top-left of merged ranges).
    if v.get("date_of_study"):
        ws["B2"] = v["date_of_study"]
    if v.get("sector_name"):
        ws["B3"] = v["sector_name"]
    if v.get("company_name"):
        ws["B4"] = v["company_name"]

    for key, row in ROW.items():
        item = v.get(key)
        if not item:
            continue
        if "data" in item and item["data"] is not None:
            ws.cell(row=row, column=3, value=item["data"])   # C = Data
        if item.get("inference"):
            ws.cell(row=row, column=4, value=item["inference"])  # D = Inference
        # Optional custom label for the three extra-parameter rows.
        if item.get("label"):
            ws.cell(row=row, column=1, value=item["label"])      # A = Parameter

    # Story block (A51:D51 merged).
    if v.get("story"):
        ws["A51"] = v["story"]

    # Output filename.
    if len(sys.argv) >= 3:
        out = sys.argv[2]
    else:
        name = (v.get("company_name") or "Company").replace(" ", "_").replace("/", "-")
        out = f"{name}_Sketchy_Stock_Checklist.xlsx"

    wb.save(out)
    print(f"Saved: {out}")


if __name__ == "__main__":
    main()
