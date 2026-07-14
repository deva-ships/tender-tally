"""The pre-build cross-check catches extraction mistakes before any Excel exists."""
import copy
import json
import os

import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tender-comparison", "scripts"))
import cross_check  # noqa: E402

from conftest import TINY, EXAMPLES  # noqa: E402


def test_clean_tender_ties_out():
    unexplained, explained, missing, dups = cross_check.check_tender(copy.deepcopy(TINY))
    assert unexplained == []
    assert explained == []
    assert missing == []


def test_wrong_rate_is_flagged_unexplained():
    t = copy.deepcopy(TINY)
    t["vendors"][0]["rates"]["1"] = 111   # Alpha item1 rate wrong; stated_total no longer matches
    unexplained, explained, missing, dups = cross_check.check_tender(t)
    assert any(v == "Alpha" for v, *_ in unexplained)


def test_explained_slip_is_not_a_failure():
    t = copy.deepcopy(TINY)
    t["vendors"][0]["stated_total"] = 237          # off by 3
    t["vendors"][0]["total_note"] = "known slip, rate governs"
    unexplained, explained, missing, dups = cross_check.check_tender(t)
    assert unexplained == []
    assert any(v == "Alpha" for v, *_ in explained)


def test_missing_quote_is_flagged():
    t = copy.deepcopy(TINY)
    del t["vendors"][1]["rates"]["2"]              # Beta did not quote item 2
    t["vendors"][1]["stated_total"] = None         # avoid a separate total mismatch
    unexplained, explained, missing, dups = cross_check.check_tender(t)
    assert any(v == "Beta" and 2 in ids for v, ids in missing)


def test_duplicate_rates_are_flagged():
    t = copy.deepcopy(TINY)
    t["vendors"][2]["rates"] = dict(t["vendors"][0]["rates"])   # Gamma == Alpha rates
    t["vendors"][2]["discount_pct"] = None
    t["vendors"][2]["stated_total"] = t["vendors"][0]["stated_total"]
    unexplained, explained, missing, dups = cross_check.check_tender(t)
    assert dups, "expected a duplicate-rates warning"


def test_real_examples_pass_cross_check():
    for name in ("electrical.json", "interior.json"):
        tender = json.load(open(os.path.join(EXAMPLES, name)))
        unexplained, explained, missing, dups = cross_check.check_tender(tender)
        assert unexplained == [], f"{name}: {unexplained}"
