"""
Build a formatted tender comparison workbook from one or more tender JSON files.

Usage:
    python build_comparison.py --out "Comparison.xlsx" electrical.json interior.json

Each JSON file describes one tender (one sheet). See examples/ and
reference/output-format.md for the schema. The script adds a Summary sheet,
then one comparison sheet per tender. Per item, the lowest rate is highlighted
green. Items a vendor did not quote are flagged amber. Vendors are ranked L1..Ln
by net payable (after any blanket discount), where L1 is the lowest.

Run self_check.py on the saved workbook afterwards to verify it.
"""
import argparse
import json

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ---- palette ----
NAVY, BLUE, GREY, LGREY = "1F4E78", "2E75B6", "D9D9D9", "F2F2F2"
GREEN, GREENF, AMBER, CREAM, GOLD = "C6EFCE", "006100", "FFEB9C", "FFF2CC", "FFD966"

WHITE_BOLD = Font(color="FFFFFF", bold=True, size=11)
BOLD = Font(bold=True)
thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
RIGHT = Alignment(horizontal="right", vertical="center")
INR = "#,##,##0"   # Indian lakh grouping


def fill(hex_):
    return PatternFill("solid", fgColor=hex_)


def short_name(name):
    """Compact vendor label for the 'Lowest bidder' column."""
    n = name.replace("Interior Decorators", "").replace("Enterprises", "").strip()
    n = n.replace("Pvt Ltd", "").replace("Corporation", "Corp.").strip()
    return n if len(n) <= 16 else n[:15] + "."


def build_sheet(ws, tender):
    canonical = tender["canonical"]
    vendors = tender["vendors"]
    names = [v["name"] for v in vendors]
    rates = {v["name"]: {int(k): val for k, val in v["rates"].items()} for v in vendors}
    nV = len(names)

    first_rate_col = 5
    last_amt_col = first_rate_col + nV * 2 - 1
    low_col = last_amt_col + 1

    # title block
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=low_col)
    c = ws.cell(1, 1, tender["title"]); c.font = Font(bold=True, size=14, color="FFFFFF"); c.alignment = CENTER; c.fill = fill(NAVY)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=low_col)
    c = ws.cell(2, 1, tender.get("subtitle", "")); c.font = Font(bold=True, size=11); c.alignment = CENTER
    ws.merge_cells(start_row=3, start_column=1, end_row=3, end_column=low_col)
    c = ws.cell(3, 1, "Lowest rate per item shown in green. Amounts in rupees. Rate x Qty = Amount. L1 is the lowest overall bidder.")
    c.font = Font(italic=True, size=9, color="555555"); c.alignment = CENTER

    hdr1, hdr2 = 5, 6
    for col, text in [(1, "No"), (2, "Item"), (3, "Unit"), (4, "Qty")]:
        ws.merge_cells(start_row=hdr1, start_column=col, end_row=hdr2, end_column=col)
        cell = ws.cell(hdr1, col, text); cell.font = WHITE_BOLD; cell.fill = fill(NAVY); cell.alignment = CENTER; cell.border = BORDER
        ws.cell(hdr2, col).border = BORDER; ws.cell(hdr2, col).fill = fill(NAVY)
    for i, name in enumerate(names):
        rc = first_rate_col + i * 2
        ws.merge_cells(start_row=hdr1, start_column=rc, end_row=hdr1, end_column=rc + 1)
        cell = ws.cell(hdr1, rc, name); cell.font = WHITE_BOLD; cell.fill = fill(BLUE); cell.alignment = CENTER; cell.border = BORDER
        ws.cell(hdr1, rc + 1).border = BORDER; ws.cell(hdr1, rc + 1).fill = fill(BLUE)
        for j, lab in ((0, "Rate"), (1, "Amount")):
            cc = ws.cell(hdr2, rc + j, lab); cc.font = WHITE_BOLD; cc.fill = fill(BLUE); cc.alignment = CENTER; cc.border = BORDER
    ws.merge_cells(start_row=hdr1, start_column=low_col, end_row=hdr2, end_column=low_col)
    cell = ws.cell(hdr1, low_col, "Lowest bidder"); cell.font = WHITE_BOLD; cell.fill = fill(NAVY); cell.alignment = CENTER; cell.border = BORDER
    ws.cell(hdr2, low_col).border = BORDER; ws.cell(hdr2, low_col).fill = fill(NAVY)

    col_total = {n: 0 for n in names}
    r = hdr2 + 1
    last_section = None
    for item in canonical:
        iid, q = item["id"], item["qty"]
        if item["section"] != last_section:
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=low_col)
            sc = ws.cell(r, 1, f"{item.get('section_no', '')}.  {item['section']}".lstrip(". "))
            sc.font = BOLD; sc.alignment = LEFT
            for cc in range(1, low_col + 1):
                ws.cell(r, cc).border = BORDER; ws.cell(r, cc).fill = fill(GREY)
            r += 1
            last_section = item["section"]
        is_credit = item.get("credit", False)
        ws.cell(r, 1, iid).alignment = CENTER
        ws.cell(r, 2, item["label"] + ("   (credit / buyback)" if is_credit else "")).alignment = LEFT
        ws.cell(r, 3, item["unit"]).alignment = CENTER
        ws.cell(r, 4, q).alignment = CENTER
        amounts = {n: rates[n][iid] * q for n in names if rates[n].get(iid) is not None}
        best = min(amounts.values()) if amounts else None
        winners = [n for n, a in amounts.items() if a == best]
        for n, a in amounts.items():
            col_total[n] += a
        for i, name in enumerate(names):
            rc = first_rate_col + i * 2
            rate = rates[name].get(iid)
            rcell, acell = ws.cell(r, rc), ws.cell(r, rc + 1)
            if rate is None:
                rcell.value = "Not quoted"; rcell.font = Font(italic=True, color="9C5700")
                rcell.fill = fill(AMBER); acell.fill = fill(AMBER); rcell.alignment = CENTER
            else:
                rcell.value = rate; rcell.number_format = INR; rcell.alignment = RIGHT
                acell.value = rate * q; acell.number_format = INR; acell.alignment = RIGHT
                if name in winners:
                    for cell in (rcell, acell):
                        cell.fill = fill(GREEN); cell.font = Font(color=GREENF, bold=True)
            rcell.border = BORDER; acell.border = BORDER
        if winners:
            txt = " / ".join(short_name(w) for w in winners) + ("  (biggest credit)" if is_credit else "")
        else:
            txt = "no bids"
        lc = ws.cell(r, low_col, txt); lc.alignment = LEFT; lc.font = Font(bold=True, color=GREENF); lc.border = BORDER
        for cc in (1, 2, 3, 4):
            ws.cell(r, cc).border = BORDER
        r += 1

    first_item_row, last_item_row = hdr2 + 1, r - 1

    # TOTAL
    total_row = r
    ws.cell(total_row, 2, "TOTAL (sum of item amounts)").font = BOLD
    ws.cell(total_row, 2).alignment = RIGHT
    for cc in range(1, 5):
        ws.cell(total_row, cc).fill = fill(LGREY); ws.cell(total_row, cc).border = BORDER
    total_cell = {}
    for i, name in enumerate(names):
        rc = first_rate_col + i * 2
        L = get_column_letter(rc + 1)
        cell = ws.cell(total_row, rc + 1, f"=SUM({L}{first_item_row}:{L}{last_item_row})")
        cell.number_format = INR; cell.font = BOLD; cell.alignment = RIGHT; cell.fill = fill(LGREY); cell.border = BORDER
        ws.cell(total_row, rc).fill = fill(LGREY); ws.cell(total_row, rc).border = BORDER
        total_cell[name] = f"{L}{total_row}"
    ws.cell(total_row, low_col).fill = fill(LGREY); ws.cell(total_row, low_col).border = BORDER

    any_discount = any(v.get("discount_pct") for v in vendors)
    net_row = total_row + (2 if any_discount else 1)
    if any_discount:
        disc_row = total_row + 1
        ws.cell(disc_row, 2, "Less blanket discount").font = Font(bold=True, italic=True)
        ws.cell(disc_row, 2).alignment = RIGHT
        for cc in range(1, 5):
            ws.cell(disc_row, cc).border = BORDER
        for i, v in enumerate(vendors):
            rc = first_rate_col + i * 2
            L = get_column_letter(rc + 1)
            cell = ws.cell(disc_row, rc + 1)
            if v.get("discount_pct"):
                pct = v["discount_pct"]
                d = ws.cell(disc_row, rc, f"-{pct}%"); d.alignment = RIGHT; d.font = Font(italic=True)
                cell.value = f"=-{total_cell[v['name']]}*{pct}/100"
                cell.number_format = INR; cell.alignment = RIGHT; cell.font = Font(italic=True, color="9C0006")
            ws.cell(disc_row, rc).border = BORDER; cell.border = BORDER
        ws.cell(disc_row, low_col).border = BORDER

    # NET PAYABLE
    ws.cell(net_row, 2, "NET PAYABLE (what the bank pays)").font = Font(bold=True, size=11)
    ws.cell(net_row, 2).alignment = RIGHT
    for cc in range(1, 5):
        ws.cell(net_row, cc).fill = fill(CREAM); ws.cell(net_row, cc).border = BORDER
    net_value = {}
    for i, v in enumerate(vendors):
        name = v["name"]; rc = first_rate_col + i * 2; L = get_column_letter(rc + 1)
        cell = ws.cell(net_row, rc + 1)
        if v.get("discount_pct"):
            cell.value = f"={total_cell[name]}+{L}{net_row-1}"   # discount cell is negative
            net_value[name] = round(col_total[name] * (1 - v["discount_pct"] / 100), 2)
        else:
            cell.value = f"={total_cell[name]}"
            net_value[name] = col_total[name]
        cell.number_format = INR; cell.font = Font(bold=True, size=11); cell.fill = fill(CREAM); cell.alignment = RIGHT; cell.border = BORDER
        ws.cell(net_row, rc).fill = fill(CREAM); ws.cell(net_row, rc).border = BORDER
    ws.cell(net_row, low_col).fill = fill(CREAM); ws.cell(net_row, low_col).border = BORDER

    # RANK
    rank_row = net_row + 1
    ws.cell(rank_row, 2, "RANK (L1 = lowest)").font = BOLD
    ws.cell(rank_row, 2).alignment = RIGHT
    order = sorted(names, key=lambda n: net_value[n])
    rank_of = {n: idx + 1 for idx, n in enumerate(order)}
    for cc in range(1, 5):
        ws.cell(rank_row, cc).border = BORDER
    for i, name in enumerate(names):
        rc = first_rate_col + i * 2
        ws.merge_cells(start_row=rank_row, start_column=rc, end_row=rank_row, end_column=rc + 1)
        lr = rank_of[name]
        cell = ws.cell(rank_row, rc, f"L{lr}")
        cell.font = Font(bold=True, size=12, color=(GREENF if lr == 1 else "000000")); cell.alignment = CENTER; cell.border = BORDER
        ws.cell(rank_row, rc + 1).border = BORDER
        if lr == 1:
            cell.fill = fill(GOLD); ws.cell(rank_row, rc + 1).fill = fill(GOLD)
    ws.cell(rank_row, low_col).border = BORDER

    # recommendation + notes
    rec_row = rank_row + 2
    winner = order[0]
    ws.merge_cells(start_row=rec_row, start_column=1, end_row=rec_row, end_column=low_col)
    rec = ws.cell(rec_row, 1,
                  f"Lowest overall bidder (L1): {winner}  =  Rs {net_value[winner]:,}. "
                  f"Next lowest (L2): {order[1]} = Rs {net_value[order[1]]:,}. "
                  f"Difference L2 - L1 = Rs {net_value[order[1]] - net_value[winner]:,}.")
    rec.font = Font(bold=True, color=NAVY, size=11); rec.alignment = LEFT; rec.fill = fill(GREEN)

    notes = tender.get("notes", [])
    if notes:
        nr = rec_row + 2
        ws.cell(nr, 1, "Notes").font = BOLD
        for text in notes:
            nr += 1
            ws.merge_cells(start_row=nr, start_column=1, end_row=nr, end_column=low_col)
            cell = ws.cell(nr, 1, "- " + text); cell.font = Font(size=9, color="555555"); cell.alignment = LEFT

    # widths + freeze
    ws.column_dimensions['A'].width = 5
    ws.column_dimensions['B'].width = 50
    ws.column_dimensions['C'].width = 7
    ws.column_dimensions['D'].width = 8
    for i in range(nV):
        rc = first_rate_col + i * 2
        ws.column_dimensions[get_column_letter(rc)].width = 10
        ws.column_dimensions[get_column_letter(rc + 1)].width = 12
    ws.column_dimensions[get_column_letter(low_col)].width = 18
    ws.freeze_panes = f"{get_column_letter(first_rate_col)}{first_item_row}"
    ws.sheet_view.showGridLines = False

    return {"net_value": net_value, "order": order, "winner": winner}


def build_summary(ws, metas):
    ws.sheet_view.showGridLines = False
    ws.merge_cells("A1:D1")
    c = ws.cell(1, 1, "TENDER COMPARISON SUMMARY"); c.font = Font(bold=True, size=14, color="FFFFFF"); c.alignment = CENTER; c.fill = fill(NAVY)
    row = 3
    for tender_name, meta in metas:
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=4)
        c = ws.cell(row, 1, tender_name); c.font = WHITE_BOLD; c.fill = fill(BLUE); c.alignment = LEFT
        row += 1
        for h, col in (("Rank", 1), ("Vendor", 2), ("Net payable (Rs)", 3), ("Vs L1 (Rs)", 4)):
            cell = ws.cell(row, col, h); cell.font = BOLD; cell.fill = fill(GREY); cell.border = BORDER; cell.alignment = CENTER
        row += 1
        l1 = meta["net_value"][meta["order"][0]]
        for idx, name in enumerate(meta["order"]):
            lr = idx + 1; val = meta["net_value"][name]
            ws.cell(row, 1, f"L{lr}").alignment = CENTER
            ws.cell(row, 2, name)
            vc = ws.cell(row, 3, val); vc.number_format = INR; vc.alignment = RIGHT
            dc = ws.cell(row, 4, (val - l1) if lr > 1 else 0); dc.number_format = INR; dc.alignment = RIGHT
            for cc in range(1, 5):
                ws.cell(row, cc).border = BORDER
            if lr == 1:
                for cc in range(1, 5):
                    ws.cell(row, cc).fill = fill(GOLD)
                ws.cell(row, 2).font = BOLD
            row += 1
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=4)
        rc = ws.cell(row, 1, f"Recommended (L1): {meta['order'][0]}  =  Rs {l1:,}")
        rc.font = Font(bold=True, color=GREENF); rc.fill = fill(GREEN); rc.alignment = LEFT
        row += 2
    for col, w in (('A', 8), ('B', 34), ('C', 18), ('D', 16)):
        ws.column_dimensions[col].width = w


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("tenders", nargs="+", help="one or more tender JSON files")
    args = ap.parse_args()

    wb = Workbook()
    ws_sum = wb.active; ws_sum.title = "Summary"
    metas = []
    for path in args.tenders:
        with open(path) as f:
            tender = json.load(f)
        ws = wb.create_sheet(tender.get("sheet_name", tender["title"][:28]))
        meta = build_sheet(ws, tender)
        metas.append((tender.get("sheet_name", "Tender"), meta))
    build_summary(ws_sum, metas)
    wb.save(args.out)
    print("SAVED:", args.out)
    for name, meta in metas:
        w = meta["order"][0]
        print(f"  {name}: L1 = {w} (Rs {meta['net_value'][w]:,})")


if __name__ == "__main__":
    main()
