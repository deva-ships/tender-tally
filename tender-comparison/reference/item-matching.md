# Matching items across vendors

The whole point of the comparison is that one item lines up across all vendors, even when they describe it differently. This is where care pays off.

## Two kinds of tender

### Pre-printed common item list (the easy case)

Many public tenders, including most bank BOQ tenders, give every vendor the same printed item list with the same quantities. Vendors only fill in rates. Here the items already match one to one, in the same order. Matching is a question of position: item 3 on one tender is item 3 on all of them.

Confirm this before relying on it. Check that the item count is the same across vendors and that a few descriptions and quantities line up. Once confirmed, build the master list from the printed sheet and map each vendor's rate onto the item in the same position.

### Free-form quotes (the harder case)

Some vendors write their own quote from scratch. Now the same item can appear under a different name, in a different order, split into two lines, or merged with another. Match by meaning, not by wording.

## How to match a free-form item

Match on the things that identify the work, not the words:

- **What the item is.** Vitrified tile flooring is the same work whether it is called "800x800 vitrified tile flooring" or "Vitrified tiles 800x800mm" or "VDF tiles 2x2".
- **Size and specification.** 12mm toughened glass is not the same as 8mm. A 56 inch fan is not a 48 inch fan. Keep them as separate items.
- **Unit.** Per square foot, per running foot, per number, or lump sum. If the unit differs, check whether it is really the same item or a different way of measuring it.
- **Quantity.** On a common BOQ the quantity is fixed, so it is a strong matching signal.
- **Where it sits.** Items in the same section (flooring, painting, partitions) tend to line up.

## Build the master list

Make one master item list per job. The cleanest source is the pre-printed BOQ if there is one. Give each item a stable id, a section, a short clear label, a unit, and a quantity. Then map every vendor onto it.

Write the label so a reader knows what the item is without the original tender. Keep the size in the label, for example "600x600 LED 36W recessed panel" or "Full height partition upto 9 foot".

## Splits and merges

- **One vendor splits an item you have as one line.** For example they quote "supply" and "install" separately for the same fan. Add the two amounts so the total for that item is comparable to vendors who quoted it as one line. Note that you combined them.
- **One vendor merges two items you have as two lines.** For example one lump sum covers two separate light fixtures. If you cannot split it fairly, keep it against the more sensible line and note that it also covers the other, so the reader is not misled.

## When you are not sure

If you cannot confidently match an item, do not force it and do not drop it. Put it on its own row, quote it for the vendors who listed it, mark the others as not quoted, and add a note. An honest "these did not match cleanly" is better than a wrong match that hides a price.

## Sanity check the matching

After matching, the sum of each vendor's mapped amounts should still equal that vendor's grand total (allowing for discounts and credits). If matching broke that tie, you moved or lost a line. Fix it. This is the same cross-check as in `extraction.md`, now guarding the matching step.
