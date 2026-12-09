"""Private data store: samples, real test cases, building facts, and each building's last report.

This data never lives in GitHub. It lives in the SharePoint folder
"19 - AI/Chris Grow/Report Puller Data" on the AspireCommercial site (Chris, 2026-12-09):

    Report Puller Data/
      buildings/{hubspot_id}/last-report.json   saved after each approved pull
      buildings/{hubspot_id}/reports/           finals sent to landlords
      samples/{type}/                           Chris's approved reports
      tests/{type}-cases.json                   real test cases
      private/building-facts.json               owner contacts and other private facts
      private/sensitive-names.txt               names list for check_no_sensitive.py

Two stores with the same methods:
- LocalStore(path): a local copy of that folder (tests, or a session that synced it).
- SharePointStore(token): Microsoft Graph with a token for the person running the pull,
  so each broker only reaches what their own Microsoft 365 account can open.
"""
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

SITE_HOST = "netorgft13341613.sharepoint.com"
SITE_PATH = "/sites/AspireCommercial"
ROOT_PATH = "19 - AI/Chris Grow/Report Puller Data"


class LocalStore:
    def __init__(self, path):
        self.root = Path(path)

    def read_json(self, rel, default=None):
        p = self.root / rel
        return json.loads(p.read_text()) if p.exists() else default

    def write_json(self, rel, data):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data, indent=1, default=str))

    def last_report(self, building_id):
        return self.read_json(f"buildings/{building_id}/last-report.json")

    def save_last_report(self, building_id, report):
        self.write_json(f"buildings/{building_id}/last-report.json", report)

    def building_facts(self, building_id):
        return (self.read_json("private/building-facts.json", {}) or {}).get(str(building_id), {})


class SharePointStore(LocalStore):
    GRAPH = "https://graph.microsoft.com/v1.0"

    def __init__(self, token=None):
        self.token = token or os.environ.get("MS_GRAPH_TOKEN")
        if not self.token:
            raise RuntimeError("MS_GRAPH_TOKEN is not set: sign in with Microsoft 365 to reach the private data folder.")
        site = self._get(f"/sites/{SITE_HOST}:{SITE_PATH}")
        self.drive = self._get(f"/sites/{site['id']}/drive")["id"]

    def _req(self, method, path, body=None, raw=False, ctype="application/json"):
        req = urllib.request.Request(self.GRAPH + path, method=method, data=body,
                                     headers={"Authorization": f"Bearer {self.token}", "Content-Type": ctype})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
            return data if raw else json.loads(data or b"{}")

    def _get(self, path):
        return self._req("GET", path)

    def _item(self, rel):
        return urllib.parse.quote(f"{ROOT_PATH}/{rel}")

    def read_json(self, rel, default=None):
        try:
            return json.loads(self._req("GET", f"/drives/{self.drive}/root:/{self._item(rel)}:/content", raw=True))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return default
            raise

    def write_json(self, rel, data):
        body = json.dumps(data, indent=1, default=str).encode()
        self._req("PUT", f"/drives/{self.drive}/root:/{self._item(rel)}:/content", body=body)
