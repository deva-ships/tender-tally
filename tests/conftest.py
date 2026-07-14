"""Shared fixtures and helpers for the test suite."""
import os
import sys

import openpyxl
import pytest

# make the skill scripts importable
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "tender-comparison", "scripts")
EXAMPLES = os.path.join(ROOT, "tender-comparison", "examples")
sys.path.insert(0, SCRIPTS)

import build_comparison  # noqa: E402
import self_check  # noqa: E402


def build_workbook(tender, path):
    """Build a single-sheet workbook from a tender dict and save it."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = tender.get("sheet_name", "Sheet")
    meta = build_comparison.build_sheet(ws, tender)
    wb.save(path)
    return meta


def load_sheet(path, tender):
    wb = openpyxl.load_workbook(path)
    return wb, wb[tender.get("sheet_name", "Sheet")]


def run_check(path, tender):
    """Reload the saved workbook and validate the sheet."""
    _, ws = load_sheet(path, tender)
    return self_check.check_sheet(ws, tender)


# ---- synthetic tenders -------------------------------------------------------
# Exercises: a clear lowest, a tie, a buyback credit, a blanket discount, ranking.
# stated_total is the sum of rate*qty including the negative credit item.
TINY = {
    "sheet_name": "Tiny",
    "title": "Tiny test tender",
    "subtitle": "synthetic",
    "canonical": [
        {"id": 1, "section_no": 1, "section": "Group A", "label": "Item one", "unit": "no", "qty": 2, "credit": False},
        {"id": 2, "section_no": 1, "section": "Group A", "label": "Item two", "unit": "no", "qty": 1, "credit": False},
        {"id": 3, "section_no": 2, "section": "Buyback", "label": "Buyback of old", "unit": "LS", "qty": 1, "credit": True},
    ],
    "vendors": [
        {"name": "Alpha", "stated_total": 240, "discount_pct": None, "rates": {"1": 100, "2": 50, "3": -10}},
        {"name": "Beta", "stated_total": 200, "discount_pct": None, "rates": {"1": 90, "2": 50, "3": -30}},
        {"name": "Gamma", "stated_total": 215, "discount_pct": 10, "rates": {"1": 80, "2": 60, "3": -5}},
    ],
    "notes": ["synthetic fixture"],
}


@pytest.fixture
def tiny():
    import copy
    return copy.deepcopy(TINY)
