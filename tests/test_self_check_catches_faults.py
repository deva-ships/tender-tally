"""
The point of the self-check is to catch mistakes. These tests prove it does, by
building a valid workbook, injecting one fault at a time, and asserting the check
reports a problem. A validator that never fails is worthless, so we test that it
fails when it should.
"""
import openpyxl
from openpyxl.styles import PatternFill
from openpyxl.utils import get_column_letter

from conftest import build_workbook, run_check


def _find_row_by_id(ws, iid):
    for r in range(7, ws.max_row + 1):
        if ws.cell(r, 1).value == iid:
            return r
    raise AssertionError(f"id {iid} not found")


def _find_row_by_label(ws, prefix):
    for r in range(7, ws.max_row + 1):
        b = ws.cell(r, 2).value
        if isinstance(b, str) and b.startswith(prefix):
            return r
    raise AssertionError(f"label {prefix!r} not found")


def _reopen(path, tender):
    wb = openpyxl.load_workbook(path)
    return wb, wb[tender.get("sheet_name", "Sheet")]


def test_baseline_is_clean(tiny, tmp_path):
    p = tmp_path / "t.xlsx"
    build_workbook(tiny, p)
    assert run_check(p, tiny)["problems"] == []


def test_catches_wrong_amount(tiny, tmp_path):
    p = tmp_path / "t.xlsx"
    build_workbook(tiny, p)
    wb, ws = _reopen(p, tiny)
    r = _find_row_by_id(ws, 1)
    ws.cell(r, 6).value = 99999          # Alpha amount for item 1 (should be 200)
    wb.save(p)
    problems = run_check(p, tiny)["problems"]
    assert any("amount" in x for x in problems), problems


def test_catches_missing_highlight(tiny, tmp_path):
    p = tmp_path / "t.xlsx"
    build_workbook(tiny, p)
    wb, ws = _reopen(p, tiny)
    r = _find_row_by_id(ws, 1)
    ws.cell(r, 10).fill = PatternFill()  # strip green from Gamma (the true min) amount cell
    wb.save(p)
    problems = run_check(p, tiny)["problems"]
    assert any("green" in x for x in problems), problems


def test_catches_broken_net_formula(tiny, tmp_path):
    p = tmp_path / "t.xlsx"
    build_workbook(tiny, p)
    wb, ws = _reopen(p, tiny)
    total_row = _find_row_by_label(ws, "TOTAL")
    net_row = _find_row_by_label(ws, "NET")
    # Gamma has a discount; drop it from the net cell so the formula is wrong
    ws.cell(net_row, 10).value = f"={get_column_letter(10)}{total_row}"
    wb.save(p)
    problems = run_check(p, tiny)["problems"]
    assert any("NET formula" in x for x in problems), problems


def test_catches_dropped_item(tiny, tmp_path):
    p = tmp_path / "t.xlsx"
    build_workbook(tiny, p)
    wb, ws = _reopen(p, tiny)
    r = _find_row_by_id(ws, 2)
    ws.cell(r, 1).value = 99             # orphan item 2 so id 2 is no longer present
    wb.save(p)
    problems = run_check(p, tiny)["problems"]
    assert any("missing" in x for x in problems), problems


def test_catches_duplicated_item(tiny, tmp_path):
    p = tmp_path / "t.xlsx"
    build_workbook(tiny, p)
    wb, ws = _reopen(p, tiny)
    r = _find_row_by_id(ws, 2)
    ws.cell(r, 1).value = 1              # now id 1 appears twice
    wb.save(p)
    problems = run_check(p, tiny)["problems"]
    assert any("duplicate" in x for x in problems), problems
