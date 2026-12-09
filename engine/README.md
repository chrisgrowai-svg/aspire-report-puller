# Report engine

Shared by every property type. Rules per type live in `../types/{type}/config.json` (format: `../PLUGIN-FORMAT.md`).

- `run.py lint`: checks every type config. Run it after any config change.
- `run.py build <building> --as-of YYYY-MM-DD --fixture file.json`: builds the report JSON plus the landlord Excel. Use `--live` instead of `--fixture` once HUBSPOT_TOKEN is set.
- `tests/test_engine.py`: hard rules plus the SWC Peek test cases.
- `tests/compare_to_sample.py`: scores an engine report against one of Chris's approved Excel files.

How it fits together: `sources.py` (read-only HubSpot pull, one building at a time) → `build.py` (raw records + type config → report JSON) → `hard_rules.py` (no-exception rules) → `render_xlsx.py` (Excel/PDF in Chris's layout). The company app calls `report_engine.pull_report()` and draws the same JSON on screen.

Not built yet: Outlook pull (each broker's own mailbox), Claude-written comment lines, proposed-change list and approval, metrics/outlook/dataGaps sections in Excel, the email-draft output (waiting on Chris, via the office-condo thread).
