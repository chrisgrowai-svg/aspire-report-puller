"""Run: python3 -m pytest tests/  (or python3 tests/test_engine.py)"""
import json, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from report_engine import pull_report
from report_engine.sources import FixtureSource
from report_engine.hard_rules import check_proposed_changes, check_report, landlord_copy


def _swc():
    return pull_report("62297850149", "2026-12-08", FixtureSource(HERE / "fixtures/synthetic-land.json"))


def test_land_005_same_20_leads_in_stage_order():
    rows = next(s for s in _swc()["sections"] if s["id"] == "leads")["rows"]
    assert len(rows) == 20
    order = ["Initial Info Sent", "Following Up - Responsive", "Following Up - Nonresponsive"]
    seq = [order.index(r["stage"]) for r in rows]
    assert seq == sorted(seq)


def test_land_002_use_from_name_suffix():
    rows = next(s for s in _swc()["sections"] if s["id"] == "leads")["rows"]
    ethan = next(r for r in rows if r["_id"] == "900000000001")
    assert ethan["leadName"] == "Blake Sample" and ethan["use"] == "Gas station"


def test_never_move_deal_to_closed():
    ok, blocked = check_proposed_changes(
        [{"objectType": "deal", "property": "dealstage", "to": "187742598", "ownerId": "1"}], runner_owner_id="1")
    assert not ok and "Closed" in blocked[0]["blockedReason"]


def test_never_touch_qualified():
    for frm, to in (("1365491059", "qualified-stage-id"), ("qualified-stage-id", "connected-stage-id")):
        ok, blocked = check_proposed_changes(
            [{"objectType": "lead", "property": "hs_pipeline_stage", "from": frm, "to": to, "ownerId": "1"}], "1")
        assert not ok


def test_only_own_records():
    ok, blocked = check_proposed_changes(
        [{"objectType": "deal", "property": "dealstage", "to": "187742595", "ownerId": "2"},
         {"objectType": "deal", "property": "dealstage", "to": "187742595", "ownerId": None},
         {"objectType": "deal", "property": "dealstage", "to": "187742595", "ownerId": "1"}], "1")
    assert len(ok) == 1 and len(blocked) == 2


def test_commission_never_in_landlord_copy():
    rep = {"sections": [{"title": "X", "audience": "landlord", "columns": [{"key": "amount", "label": "Amount"}], "rows": []}]}
    assert check_report(rep)[0]["level"] == "ERROR"


def test_landlord_copy_drops_broker_sections():
    rep = {"sections": [{"audience": "broker"}, {"audience": "landlord"}], "dataGaps": [1], "proposedChanges": [1], "checks": [1]}
    lc = landlord_copy(rep)
    assert len(lc["sections"]) == 1 and not lc["dataGaps"] and not lc["proposedChanges"]


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn(); print("PASS", name)
            except AssertionError as e:
                fails += 1; print("FAIL", name, e)
    sys.exit(1 if fails else 0)
