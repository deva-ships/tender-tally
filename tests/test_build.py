"""The build produces correct rankings, discounts, credits, and a clean self-check."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tender-comparison", "scripts"))
import build_comparison  # noqa: E402

from conftest import build_workbook, run_check, EXAMPLES  # noqa: E402
import json  # noqa: E402


def test_ranking_uses_net_payable_with_discount(tiny, tmp_path):
    meta = build_workbook(tiny, tmp_path / "tiny.xlsx")
    # Gamma 215 * 0.9 = 193.5 wins over Beta 200 and Alpha 240
    assert meta["winner"] == "Gamma"
    assert meta["order"] == ["Gamma", "Beta", "Alpha"]
    assert meta["net_value"]["Gamma"] == 193.5
    assert meta["net_value"]["Beta"] == 200
    assert meta["net_value"]["Alpha"] == 240


def test_valid_workbook_passes_self_check(tiny, tmp_path):
    build_workbook(tiny, tmp_path / "tiny.xlsx")
    res = run_check(tmp_path / "tiny.xlsx", tiny)
    assert res["problems"] == []
    assert res["n_found"] == res["n_total"] == 3


def test_credit_item_biggest_credit_is_lowest(tiny, tmp_path):
    # item 3 is a credit; Beta gives -30 (biggest credit) so Beta must be the row min
    build_workbook(tiny, tmp_path / "tiny.xlsx")
    res = run_check(tmp_path / "tiny.xlsx", tiny)
    assert res["problems"] == []  # highlight logic validated inside check_sheet


def test_examples_build_and_pass(tmp_path):
    """The bundled example tenders build and self-check clean."""
    for name in ("electrical.json", "interior.json"):
        tender = json.load(open(os.path.join(EXAMPLES, name)))
        out = tmp_path / f"{name}.xlsx"
        build_workbook(tender, out)
        res = run_check(out, tender)
        assert res["problems"] == [], f"{name}: {res['problems']}"


def test_examples_rank_l1_as_the_min_net(tmp_path):
    """L1 must be the vendor with the lowest net payable, and the order sorted."""
    for name in ("electrical.json", "interior.json"):
        tender = json.load(open(os.path.join(EXAMPLES, name)))
        meta = build_workbook(tender, tmp_path / f"{name}.xlsx")
        nets = meta["net_value"]
        assert meta["winner"] == meta["order"][0]
        assert nets[meta["winner"]] == min(nets.values())
        assert meta["order"] == sorted(nets, key=lambda n: nets[n])
