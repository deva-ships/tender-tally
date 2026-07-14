"""
Pre-build guard against extraction mistakes.

Reads one or more tender JSON files and, for each vendor, adds up rate times
quantity across all items and compares it to the grand total the vendor wrote on
their tender (the `stated_total` field). This is the single most important check
on the extraction step, because it catches a misread rate or quantity before any
Excel is built.

Rules:
  - If a vendor's computed total equals their stated total, they tie out. Good.
  - If they differ and the vendor has a `total_note`, the difference is treated as
    explained (for example a known arithmetic slip on the vendor's own tender,
    where the quoted rate governs). It is printed but not counted as a failure.
  - If they differ with no `total_note`, it is an UNEXPLAINED discrepancy. Either
    a rate or quantity was misread, or the stated total was misread. Re-read that
    tender. The script exits non-zero so the workflow stops here.

It also flags:
  - vendors who did not quote every item (cannot be fairly totalled),
  - pairs of vendors with identical rates (a likely duplicate scan).

Usage:
    python cross_check.py electrical.json interior.json
"""
import argparse
import json
import sys


def check_tender(tender):
    canonical = tender["canonical"]
    qty = {it["id"]: it["qty"] for it in canonical}
    ids = [it["id"] for it in canonical]
    unexplained, explained, missing_lines, dup_lines = [], [], [], []

    rate_maps = {}
    for v in tender["vendors"]:
        rates = {int(k): val for k, val in v["rates"].items()}
        rate_maps[v["name"]] = rates
        computed = sum((rates.get(i) or 0) * qty[i] for i in ids)
        stated = v.get("stated_total")
        not_quoted = [i for i in ids if rates.get(i) is None]
        if not_quoted:
            missing_lines.append((v["name"], not_quoted))
        if stated is None:
            continue
        if computed != stated:
            line = (v["name"], computed, stated, computed - stated, v.get("total_note"))
            (explained if v.get("total_note") else unexplained).append(line)

    # duplicate scan detection: identical rate maps
    seen = list(rate_maps.items())
    for i in range(len(seen)):
        for j in range(i + 1, len(seen)):
            if seen[i][1] == seen[j][1]:
                dup_lines.append((seen[i][0], seen[j][0]))

    return unexplained, explained, missing_lines, dup_lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tenders", nargs="+")
    args = ap.parse_args()

    ok = True
    for path in args.tenders:
        with open(path) as f:
            tender = json.load(f)
        unexplained, explained, missing, dups = check_tender(tender)
        name = tender.get("sheet_name", path)
        print(f"\n=== {name} ===")
        n_vendors = len(tender["vendors"])
        n_items = len(tender["canonical"])
        tied = n_vendors - len(unexplained) - len(explained)
        print(f"{n_vendors} vendors x {n_items} items. {tied} tie out exactly.")
        for v, comp, stated, diff, note in explained:
            print(f"  explained: {v} computed {comp:,} vs stated {stated:,} (diff {diff:+,}). Note: {note}")
        for v, notq in missing:
            print(f"  note: {v} did not quote items {notq} (cannot be fairly totalled).")
        for a, b in dups:
            print(f"  possible duplicate scan: {a} and {b} have identical rates.")
        if unexplained:
            ok = False
            print(f"  !! {len(unexplained)} UNEXPLAINED discrepancy(ies) - re-read these tenders:")
            for v, comp, stated, diff, _ in unexplained:
                print(f"     {v}: computed {comp:,} vs stated {stated:,} (diff {diff:+,})")
        elif not explained and not missing:
            print("  OK  every vendor ties out.")

    print("\n" + ("CROSS-CHECK PASSED" if ok else "CROSS-CHECK FAILED - fix extraction before building"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
