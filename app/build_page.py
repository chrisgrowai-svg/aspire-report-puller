"""Build the in-page app (app/dist/index.html) from this repo.

The page runs entirely inside a claude.ai artifact: it reads HubSpot with each viewer's own
connector, builds the report with a JavaScript port of engine/report_engine/build.py, and
draws it on screen and as Excel. Everything it needs is baked in from this repo (building
list, type rules, stage labels, banner), so it never depends on a project thread.
No sensitive data goes in: only the files that already pass check_no_sensitive.py.

    python3 app/build_page.py            # -> app/dist/index.html (CDN ExcelJS)
    python3 app/build_page.py --local X  # use a local exceljs.min.js path (for testing)
"""
import base64, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCELJS_CDN = "https://cdnjs.cloudflare.com/ajax/libs/exceljs/4.4.0/exceljs.min.js"
ENGINE_VERSION = "page-0.2"
# Where "Save to SharePoint" puts the Excel (Report Puller Data/reports). A Power Automate flow
# on that folder turns each new .xlsx into a PDF (see app/PDF-FLOW.md).
SHAREPOINT = {"driveId": "b!4d8bdwAK-k-A77UtsjAFExzefpjeXkxLnGhVCgIgK_Zu_GEvYLpDRKJIs2X8UxwL",
              "reportsFolderId": "01Q4X3HXV4ZJGGOEUVIVGZ7XMTJ5YWXTND"}

DEAL_STAGE_ORDER = ["990036394", "1340000899", "1365645876", "187742594", "187742595", "187742103",
                    "989224514", "989224515", "1428876930", "1441951564", "187742598", "187742599"]
LEAD_STAGE_ORDER = ["new-stage-id", "1365491059", "attempting-stage-id", "connected-stage-id", "1429473863",
                    "qualified-stage-id", "1361927502", "unqualified-stage-id", "1439855931"]


def stage_labels(types):
    labels = {}
    for c in types.values():
        for blk in ("deals", "leads"):
            for k in ("listStages", "countOnlyStages", "excludeStages", "hiddenStages"):
                v = c.get(blk, {}).get(k)
                if isinstance(v, dict):
                    labels.update(v)
        for s in c.get("sections", []):
            if isinstance(s.get("stages"), dict):
                for k, v in s["stages"].items():
                    labels.setdefault(k, v)
    return labels


def main():
    exceljs = EXCELJS_CDN
    if "--local" in sys.argv:
        exceljs = sys.argv[sys.argv.index("--local") + 1]
    buildings = json.loads((ROOT / "buildings.json").read_text())["buildings"]
    types = {p.parent.name: json.loads(p.read_text()) for p in sorted((ROOT / "types").glob("*/config.json"))}
    banner = "data:image/png;base64," + base64.b64encode(
        (ROOT / "engine/report_engine/assets/banner.png").read_bytes()).decode()
    data = {"buildings": buildings, "types": types, "stageLabels": stage_labels(types),
            "dealStageOrder": DEAL_STAGE_ORDER, "leadStageOrder": LEAD_STAGE_ORDER, "banner": banner, "sharepoint": SHAREPOINT}
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    html = (ROOT / "app/template.html").read_text()
    html = html.replace("__DATA_JSON__", blob).replace("__EXCELJS_SRC__", exceljs).replace("__ENGINE_VERSION__", ENGINE_VERSION)
    out = ROOT / "app/dist/index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html)
    print(f"wrote {out} ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
