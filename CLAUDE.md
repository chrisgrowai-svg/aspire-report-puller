# Aspire report puller

Activity reports for Aspire CRE buildings. The engine is in `engine/`, there is one rules folder per property type in `types/`, and the config format is in `PLUGIN-FORMAT.md`.

## Hard rules for anyone working in this repo
- **No sensitive data in GitHub, ever.** That means no tenant, deal, lead or contact names, emails, phone numbers, dollar figures, sample reports, real test cases or last-report state. Those live in the private SharePoint data folder and are read at run time. Run `sh engine/tools/install_hook.sh` once after cloning. CI runs the same check.
- **The engine must run on its own.** It may not depend on a Claude project thread, project files or a chat's connectors. v1 failed because an app button could only start a fresh session that had none of those. Everything a run needs comes from this repo, the private data folder, and credentials passed to it. The request id travels in the request.
- **Nothing runs on a timer.** A pull starts only when a person asks.
- **HubSpot is read-only** except for changes the approving broker accepts. Never move a deal to Closed. Never move a lead into or out of Qualified. Outlook is read-only. These rules are enforced in `engine/report_engine/hard_rules.py`.

## Checks
`python3 engine/run.py lint` · `python3 engine/tests/test_engine.py` · `python3 engine/tools/check_no_sensitive.py --all`
