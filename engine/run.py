"""Command line for the report engine.

  python3 run.py lint                                    check every types/*/config.json
  python3 run.py build <building> --as-of 2026-12-08 --fixture raw.json [--out DIR] [--broker]
  python3 run.py build <building> --as-of 2026-12-08 --live          (needs HUBSPOT_TOKEN)

<building> is a HubSpot Assignment id or the exact name in buildings.json.
Writes {name} - Activity Report {date}.json and .xlsx (landlord copy) to --out.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from report_engine import pull_report  # noqa: E402
from report_engine.registry import lint_all  # noqa: E402
from report_engine.render_xlsx import render  # noqa: E402
from report_engine.sources import FixtureSource, HubSpotSource  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("lint")
    b = sub.add_parser("build")
    b.add_argument("building")
    b.add_argument("--as-of", required=True)
    b.add_argument("--fixture")
    b.add_argument("--live", action="store_true")
    b.add_argument("--out", default=".")
    b.add_argument("--broker", action="store_true", help="include broker-only sections")
    a = ap.parse_args(argv)

    if a.cmd == "lint":
        bad = 0
        for t, res in lint_all().items():
            errs = [m for lvl, m in res if lvl == "ERROR"]
            bad += len(errs)
            print(f"{t}: {'OK' if not res else f'{len(errs)} error(s), {len(res) - len(errs)} warning(s)'}")
            for lvl, m in res:
                print(f"  {lvl} {m}")
        return 1 if bad else 0

    source = HubSpotSource() if a.live else FixtureSource(a.fixture)
    report = pull_report(a.building, a.as_of, source)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = f"{report['building']['name']} - Activity Report {a.as_of}"
    (out / f"{stem}.json").write_text(json.dumps(report, indent=1, default=str))
    render(report, out / f"{stem}.xlsx", audience="broker" if a.broker else "landlord")
    errors = [c for c in report["checks"] if c["level"] == "ERROR"]
    for c in report["checks"]:
        print(f"{c['level']} {c['message']}")
    print(f"Wrote {out / stem}.json and .xlsx")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
