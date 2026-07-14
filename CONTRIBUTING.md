# Contributing to TenderTally

Thanks for your interest. This project is small and practical. The aim is a skill that reads vendor tenders and produces an honest item-by-item comparison, with checks that make mistakes hard to ship.

## Setup

```
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
```

## Run the tests

```
pytest
```

The suite includes fault-injection tests that corrupt a workbook and confirm the self-check catches the fault. If you change the build or the checks, keep these passing. A validator that cannot fail is not a validator.

## Run the pipeline on the example data

```
cd tender-comparison
python scripts/cross_check.py examples/electrical.json examples/interior.json
python scripts/build_comparison.py --out "out.xlsx" examples/electrical.json examples/interior.json
python scripts/self_check.py --xlsx "out.xlsx" examples/electrical.json examples/interior.json
```

## Conventions

- **Never commit real tender data.** Real vendor names, rates, scanned PDFs, and built workbooks stay out of the repo. The `.gitignore` already excludes `input/`, `output/`, `sample/`, and `.private/`. The bundled examples are fictional.
- **Writing style for skill copy.** Plain declarative language, short sentences, no em dashes. This applies to `SKILL.md` and everything under `reference/`.
- **Keep the checks honest.** Every item traceable to a tender, nothing dropped, the quoted rate governs over a miscalculated total.

## Repackage the skill

```
./scripts/package_skill.sh
```

This rebuilds `tender-comparison.zip` for upload to claude.ai.
