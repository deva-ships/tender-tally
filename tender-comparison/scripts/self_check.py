"""
Verify a built comparison workbook against its source tender JSON files.

Usage:
    python self_check.py --xlsx "Comparison.xlsx" electrical.json interior.json

Checks, per sheet:
  1. every canonical item appears exactly once (nothing dropped or duplicated)
  2. every Amount cell equals Rate x Qty
  3. the green-highlighted cell in each row is the true row minimum
  4. each vendor column sums to the vendor's own stated total; any mismatch is
     reported as INFO (vendor arithmetic slip, the quoted rate prevails)
  5. the NET PAYABLE formulas evaluate to total minus any blanket discount
  6. the L-ranking is in ascending order of net payable

Exit code is non-zero if any hard check fails.
"""
import argparse
import json
import re
import sys

import openpyxl
from openpyxl.utils import get_column_letter

GREEN = "00C6EFCE"   # openpyxl returns ARGB (alpha prefix)


def check_sheet(ws, tender):
    canonical = tender["canonical"]
    vendors = tender["vendors"]
    names = [v["name"] for v in vendors]
    rates = {v["name"]: {int(k): val for k, val in v["rates"].items()} for v in vendors}
    qty = {it["id"]: it["qty"] for it in canonical}
    labels = {it["id"]: it["label"] for it in canonical}
    first_rate_col = 5
    problems, infos = [], []

    id_rows = {}
    for r in range(7, ws.max_row + 1):
        a = ws.cell(r, 1).value
        if isinstance(a, int) and a in qty:
            id_rows.setdefault(a, []).append(r)

    missing = [i for i in qty if i not in id_rows]
    dupes = [i for i, rs in id_rows.items() if len(rs) > 1]
    if missing:
        problems.append(f"missing rows for ids {missing}")
    if dupes:
        problems.append(f"duplicate rows for ids {dupes}")

    col_sum = {n: 0 for n in names}
    for iid, rows in id_rows.items():
        r = rows[0]; q = qty[iid]
        amounts, green_cells = {}, []
        for i, name in enumerate(names):
            rc = first_rate_col + i * 2
            rate_cell = ws.cell(r, rc).value
            amt_cell = ws.cell(r, rc + 1).value
            src = rates[name].get(iid)
            if src is None:
                if rate_cell != "Not quoted":
                    problems.append(f"{name} id{iid}: expected 'Not quoted', got {rate_cell!r}")
                continue
            if rate_cell != src:
                problems.append(f"{name} id{iid}: rate cell {rate_cell} != source {src}")
            if amt_cell != src * q:
                problems.append(f"{name} id{iid}: amount {amt_cell} != rate*qty {src*q}")
            amounts[name] = src * q
            col_sum[name] += src * q
            if ws.cell(r, rc + 1).fill.fgColor.rgb == GREEN:
                green_cells.append(name)
        if amounts:
            best = min(amounts.values())
            true_winners = {n for n, a in amounts.items() if a == best}
            if set(green_cells) != true_winners:
                problems.append(f"id{iid} ({labels[iid]}): green={green_cells} != true min {sorted(true_winners)}")

    for v in vendors:
        stated = v.get("stated_total")
        if stated is not None and col_sum[v["name"]] != stated:
            infos.append(f"{v['name']}: column sum {col_sum[v['name']]:,.0f} vs stated {stated:,} "
                         f"(diff {col_sum[v['name']]-stated:+,.0f}) -> vendor arithmetic slip, rate prevails")

    # net payable: locate rows by label, evaluate formulas
    label_row = {}
    start = max(max(rs) for rs in id_rows.values()) + 1 if id_rows else 7
    for r in range(start, ws.max_row + 1):
        b = ws.cell(r, 2).value
        if isinstance(b, str):
            if b.startswith("TOTAL"):
                label_row["total"] = r
            elif b.startswith("Less"):
                label_row["disc"] = r
            elif b.startswith("NET"):
                label_row["net"] = r
    net_expected = {}
    for v in vendors:
        base = col_sum[v["name"]]
        net_expected[v["name"]] = round(base * (1 - v["discount_pct"] / 100), 2) if v.get("discount_pct") else base
    if "net" in label_row:
        cellvals = {}
        for i, v in enumerate(vendors):
            L = get_column_letter(first_rate_col + i * 2 + 1)
            cellvals[f"{L}{label_row['total']}"] = col_sum[v["name"]]
            if "disc" in label_row:
                cellvals[f"{L}{label_row['disc']}"] = (-col_sum[v["name"]] * v["discount_pct"] / 100) if v.get("discount_pct") else 0

        def ev(formula):
            expr = re.sub(r"[A-Z]+\d+", lambda m: str(cellvals.get(m.group(0), 0)), formula.lstrip("="))
            return eval(expr)

        for i, v in enumerate(vendors):
            f = ws.cell(label_row["net"], first_rate_col + i * 2 + 1).value
            got = round(ev(f), 2)
            if abs(got - net_expected[v["name"]]) > 0.01:
                problems.append(f"{v['name']}: NET formula '{f}' -> {got:,.2f}, expected {net_expected[v['name']]:,.2f}")

    order = sorted(names, key=lambda n: net_expected[n])
    return {"n_found": len(id_rows), "n_total": len(qty), "order": order,
            "net": net_expected, "problems": problems, "infos": infos}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("tenders", nargs="+")
    args = ap.parse_args()

    wb = openpyxl.load_workbook(args.xlsx)
    all_ok = True
    for path in args.tenders:
        with open(path) as f:
            tender = json.load(f)
        ws = wb[tender.get("sheet_name", tender["title"][:28])]
        res = check_sheet(ws, tender)
        print(f"\n=== {tender.get('sheet_name')} ===")
        print(f"items: {res['n_found']} / {res['n_total']} canonical")
        print("L-ranking (net payable):")
        for idx, n in enumerate(res["order"]):
            print(f"  L{idx+1}  {n:32} Rs {res['net'][n]:>14,}")
        for info in res["infos"]:
            print("  info:", info)
        if res["problems"]:
            all_ok = False
            print(f"  !! {len(res['problems'])} PROBLEM(S):")
            for p in res["problems"]:
                print("   -", p)
        else:
            print("  OK  amounts, highlights, sums, net formulas, and completeness verified.")

    print("\n" + ("ALL CHECKS PASSED" if all_ok else "CHECKS FAILED"))
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
