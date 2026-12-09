"""Aspire CRE activity report engine.

One entry point for every caller (CLI today, the company app later):

    from report_engine import pull_report
    report = pull_report(building_id, as_of="2026-12-08", source=HubSpotSource(...))

The engine turns raw HubSpot/Outlook records into report JSON (schema
"activity-report/1"). Excel, PDF and the in-app view are all drawn from that JSON.
Property-type rules live in report-puller/types/{type}/config.json (see
PLUGIN-FORMAT.md). Rules with no exceptions live in hard_rules.py.
"""
from .registry import load_building, load_type_config, ROOT
from .build import build_report
from .hard_rules import check_report, check_proposed_changes

SCHEMA = "activity-report/1"


def pull_report(building_id, as_of, source, period_days=None):
    """Fetch raw records for one building from `source` and build its report JSON."""
    building = load_building(building_id)
    config = load_type_config(building["assetType"])
    raw = source.fetch(building, config)
    report = build_report(building, config, raw, as_of=as_of, period_days=period_days)
    report["checks"] += check_report(report)
    return report
