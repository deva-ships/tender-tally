# The tender JSON and the Excel layout

## The tender JSON

You write one JSON file per job. `build_comparison.py` turns each file into one comparison sheet. See `examples/electrical.json` and `examples/interior.json` for full working files.

```json
{
  "sheet_name": "Interior",
  "title": "CANARA BANK - VILE PARLE EAST-II BRANCH - INTERIOR FURNISHING WORKS",
  "subtitle": "Item-by-item vendor comparison  (6 bidders, 30 items)",
  "gst_note": "Totals are exclusive of GST, as stated on the tenders.",
  "canonical": [
    {"id": 1, "section_no": 1, "section": "Preliminary",
     "label": "Dismantling of old furniture and ceiling", "unit": "Job", "qty": 1, "credit": false},
    {"id": 30, "section_no": 14, "section": "Buyback (credit)",
     "label": "Buyback of old items", "unit": "LS", "qty": 1, "credit": true}
  ],
  "vendors": [
    {"name": "R.S. Constructions", "source_file": "2026-07-01 12-40.pdf",
     "stated_total": 1161535, "discount_pct": null, "final_after_discount": null,
     "rates": {"1": 25000, "30": -35000}}
  ],
  "notes": ["Item 30 is a credit. The amount is negative."]
}
```

### Fields

- `sheet_name` - short tab name for this job.
- `title` - the banner across the top of the sheet.
- `subtitle` - one line under the banner. Optional.
- `gst_note` - one line stating the tax basis. Optional.
- `canonical` - the master item list. One object per item:
  - `id` - stable integer, unique within the job. Shown in the No column.
  - `section_no`, `section` - group heading. Consecutive items with the same section sit under one banner row.
  - `label` - short clear description of the item.
  - `unit`, `qty` - the unit and the quantity. Quantity is shared across vendors.
  - `credit` - true only for a buyback or credit item whose amount is negative. Default false.
- `vendors` - one object per vendor:
  - `name` - full vendor name, shown in the column header.
  - `source_file` - the file this came from, for traceability.
  - `stated_total` - the grand total the vendor wrote on their tender, used for the cross-check. Use the total after any buyback but before any blanket discount.
  - `discount_pct` - a blanket percentage discount applied at the bottom of the tender, or null.
  - `final_after_discount` - the vendor's own final figure after the discount, if they wrote one. For reference only.
  - `rates` - a map from item id (as a string) to that vendor's rate. Use a negative rate for a credit item. Omit an id, or set it to null, if the vendor did not quote it.
- `notes` - lines printed at the bottom of the sheet. Use them for discounts, credits, duplicates, and slips.

### How totals are decided

The scripts compute each vendor's total from the rates, as the sum of rate times quantity across all items. This is the honest total and it is what the sheet sums to.

- If a vendor gave a blanket discount, net payable is that total minus the discount.
- If a vendor's `stated_total` differs from the computed total, the self-check reports it as info. The quoted rate governs, so the computed total is used and a note explains the gap.

## The Excel layout

Each comparison sheet is laid out like a standard tender analysis so a contractor reads it without explanation.

- Rows 1 to 3: title, subtitle, and a one-line legend.
- Row 5: vendor names, each spanning that vendor's two columns.
- Row 6: `No | Item | Unit | Qty` then `Rate | Amount` for each vendor, then `Lowest bidder`.
- Item rows, grouped under bold section banners. In each row the lowest rate is filled green, and the Lowest bidder column names that vendor. An item a vendor did not quote shows "Not quoted" on an amber fill.
- `TOTAL` row: sum of amounts per vendor.
- `Less blanket discount` row: only when at least one vendor gave a discount.
- `NET PAYABLE` row: total minus discount.
- `RANK` row: L1 to Ln, L1 is the lowest net payable, shown in gold.
- A recommendation line naming L1 and the gap to L2.
- A Notes block.

The Summary sheet lists, for each job, the ranking and the recommended L1 vendor.

Colours: green means lowest, gold means the L1 winner, amber means not quoted. Amounts use Indian digit grouping.

## Credits and the meaning of "lowest"

For a normal cost item the lowest amount is the smallest number, and that is best for the buyer. For a credit item, such as buyback of old material, the amount is negative and the best offer is the largest credit, which is the most negative number. The smallest number is still the best in both cases, so the green highlight is correct either way. The sheet marks the credit row and says "biggest credit" in the Lowest bidder column.
