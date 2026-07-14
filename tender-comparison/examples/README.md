# Worked example

These two files are a complete example pair of tender JSON files for one job. The vendor names and rates are fictional, but the structure is exactly what real tenders produce. Use them as a template for the schema and to see the workflow end to end.

- `electrical.json` - an electrical works tender. 7 vendors, 35 items. Every vendor quoted every item and every column total ties to the vendor's own stated total.
- `interior.json` - an interior furnishing tender. 6 vendors, 30 items. This one exercises the tricky cases:
  - item 30 is a **buyback credit** with negative rates,
  - two vendors (Regal Interior Decorators, Nova Furniture Mart) applied a **blanket discount**,
  - one vendor (Craftline Interiors) has an **arithmetic slip** on their own tender, so their column total is 3000 more than the total they wrote,
  - a **duplicate scan** of one vendor (Maple Interiors) was in the source folder and is counted once.

## Rebuild the comparison from these files

```
python ../scripts/cross_check.py electrical.json interior.json
python ../scripts/build_comparison.py --out "Tender Comparison.xlsx" electrical.json interior.json
python ../scripts/self_check.py --xlsx "Tender Comparison.xlsx" electrical.json interior.json
```

The cross-check prints CROSS-CHECK PASSED with one explained line for the Craftline Interiors slip. The self-check prints ALL CHECKS PASSED. A pre-built copy of the result is in `Example Comparison (anonymized).xlsx`.

The schema for these files is documented in `../reference/output-format.md`.
