# Edge cases

These come up often. Each one, once you know it, is simple. Missing them quietly corrupts the comparison, so read this before you finalise.

## Blanket discount at the bottom

Some vendors quote item rates, total them, then take a percentage off the whole tender. The item rates are not discounted, only the final figure is.

Handle it like this:
- Record the item rates as written. Do not pre-discount them.
- Set `discount_pct` for that vendor in the JSON.
- The sheet shows a Less blanket discount row and a NET PAYABLE row. The ranking uses net payable.

Compare like with like. If one vendor discounts the whole tender and another does not, the fair comparison is net payable against net payable, not item rate against item rate. The per-item green highlight still uses raw rates, which is fine for spotting who is keen on a given item, but the overall L1 ranking must use net payable.

If you can confirm the discount by arithmetic, do. A discount line of 221322.78 on a total of 1756530 is 12.6 percent, which confirms both the percentage and the pre-discount total.

## Buyback or credit items (negative amounts)

A tender can include a line where the vendor pays the client, such as buyback of old furniture, panels, or scrap. This is a credit. Its amount is negative and it is subtracted from the total.

Handle it like this:
- Mark the item `"credit": true` in the master list.
- Enter the vendor's rate as a negative number.
- The best offer is the largest credit, which is the most negative number. The lowest-number rule still picks it, so the green highlight is correct. The sheet labels the row and writes "biggest credit".

Do not let a credit flip a sign by accident. Check that each vendor's total still ties out after the credit is subtracted.

## Vendor arithmetic slip

A vendor's own total sometimes does not equal the sum of their item amounts, because they made a mistake on their sheet. A common one: they write the correct rate but a wrong amount on one line.

Example seen in practice: a vendor wrote rate 150 and amount 92250 on a quantity of 635. But 150 times 635 is 95250, not 92250. Their grand total used the wrong 92250, so their stated total was 3000 short.

Handle it like this:
- The quoted rate is the truth. Keep the rate.
- Use the corrected total, which is the sum of rate times quantity.
- Add a note stating the vendor's written total, the corrected total, the difference, and the cause.

This is standard tender practice: where rate and amount disagree, the rate prevails. The self-check reports this as info, not a failure, because your extraction is correct and the vendor is the one who slipped.

## Duplicate scan of the same tender

The same tender is sometimes in the input folder twice under two file names. If you add it twice you double count a vendor and corrupt the ranking.

Handle it like this:
- Compare vendor name and rates. If they match, it is the same tender.
- Include it once. Note the duplicate file so the reader knows it was seen and set aside.

## An item a vendor did not quote

A vendor may leave an item blank, or omit it from a free-form quote.

Handle it like this:
- Record the rate as not quoted, which in the JSON means omit the id or set it to null.
- The sheet shows "Not quoted" on an amber fill. The item is never dropped and a blank is never read as zero.
- A vendor who did not quote every item cannot be fairly ranked on total against vendors who did. Point this out. Their total covers fewer items, so a straight total comparison is misleading. Say so in the report and in a note.

## Quantities that differ between vendors

On a common BOQ the quantity is fixed, so all vendors share it. But a free-form quote can carry a different quantity for the same item, or a vendor can measure the same work a different way.

Handle it like this:
- If the quantities genuinely differ, the amounts are not directly comparable. Prefer comparing rate per unit, and flag the quantity difference.
- If one vendor simply rounded a quantity, for example 909 instead of 909.60, note it. A small rounding on one line rarely changes the ranking, but record it so the total is explainable.

## Totals before or after tax

Most BOQ tenders quote rates exclusive of GST and add tax at the end. Keep every vendor on the same basis. If all are pre-tax, compare pre-tax and state it. Do not compare one vendor's pre-tax total against another's post-tax total.

## More than one job in the folder

One folder can hold two different jobs, such as an electrical tender and an interior tender for the same site. They are different item lists and must not be mixed. Give each job its own JSON and its own sheet. The Summary sheet ties them together at the top.
