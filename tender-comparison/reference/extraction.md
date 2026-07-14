# Reading tenders and pulling out the rates

## File types

- **Scanned PDF or image.** No text layer. Render to an image and read by eye. This is the common case for bank and government tenders.
- **Digital PDF with a text layer.** You can often read the text directly, but still render to an image if the layout is a complex table, because column alignment matters and text order can be scrambled.
- **Excel.** Read the cells directly. Watch for merged cells and for rate and amount columns.
- **Word.** Read the tables directly.

When in doubt, render to an image. Reading the page the way a person would is the most reliable method for messy tenders.

## Rendering scanned pages

```
python scripts/render_tender.py --indir "input" --outdir "pages" --dpi 200
```

200 DPI is a good default for full pages. Go higher if handwriting is small.

Read every page image, in order. A tender usually runs several pages. Do not stop at page one.

## Zooming into a single cell

Handwritten rates are sometimes unclear. A digit can read as 150 or 750, or an amount can look like 92250 or 95250. When one cell matters, crop into just that cell at high DPI.

```
python scripts/render_tender.py --pdf "input/vendor.pdf" --page 1 --outdir "pages" \
    --dpi 600 --crop 0.55 0.30 1.00 0.42
```

The four crop numbers are fractions of the page: left, top, right, bottom, each from 0 to 1. Start with a rough box around the row, then tighten it. Reading the amount next to the rate often settles which digit is correct, because amount divided by quantity gives the rate.

## What to capture per vendor

For each vendor, for every item on the tender:

- the rate
- the unit and the quantity (these are usually the same across vendors on a pre-printed tender, but confirm)
- the amount, so you can cross-check

Also capture, once per vendor:

- the vendor name (from the stamp, letterhead, or signature block)
- the grand total the vendor wrote
- any blanket discount line at the bottom
- any buyback or credit line

## The total cross-check (do this every time)

After you record a vendor's rates, add up rate times quantity across all items and compare to the grand total printed on that tender.

- **They match.** Good. Your reading of that tender is internally consistent.
- **They do not match.** Stop and find out why. There are only two causes:
  1. You misread a rate or a quantity. Re-read the page, zoom into the suspect cell, and fix it.
  2. The vendor made an arithmetic mistake on their own tender. This happens. Confirm it by zooming into the line where the amount does not equal rate times quantity. If the vendor wrote a rate of 150 but an amount of 92250 on a quantity of 635, their amount is wrong because 150 times 635 is 95250. Keep the rate. See `edge-cases.md`.

A discount line or a buyback credit also explains a difference between the sum of items and the final figure. Account for those before deciding something is wrong.

Do not move on from a tender until its numbers tie out or you can explain in one sentence why they do not.

## Tips

- Read the amount as well as the rate. The amount is a free check on the rate.
- Watch the units. A rate can be per running foot, per square foot, per number, or a lump sum. The unit tells you how the amount is formed.
- Note the currency and whether totals are before or after tax. Most Indian BOQ tenders quote rates exclusive of GST and say so.
- Keep a short note next to anything you were unsure about, so the final file can carry an honest caveat.
