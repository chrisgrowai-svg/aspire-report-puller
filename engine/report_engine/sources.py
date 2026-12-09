"""Where raw records come from. Each source has fetch(building, config) -> raw dict (see build.py).

- FixtureSource: reads a saved raw JSON file (tests, offline runs).
- HubSpotSource: live HubSpot REST API with a private-app token from the HUBSPOT_TOKEN
  environment variable. Read-only: it never writes. Deals and leads are pulled per building
  through the building's Assignment record (never one search across buildings).
"""
import json
import os
import urllib.request

ASSIGNMENT_OBJECT = "p46061049_office_projects"


class FixtureSource:
    def __init__(self, path):
        self.path = path

    def fetch(self, building, config):
        return json.loads(open(self.path).read())


class HubSpotSource:
    BASE = "https://api.hubapi.com"

    def __init__(self, token=None):
        self.token = token or os.environ.get("HUBSPOT_TOKEN")
        if not self.token:
            raise RuntimeError("HUBSPOT_TOKEN is not set. Ask an admin for a read-only HubSpot private app token.")

    def _req(self, method, path, body=None):
        req = urllib.request.Request(self.BASE + path, method=method,
                                     data=json.dumps(body).encode() if body is not None else None,
                                     headers={"Authorization": f"Bearer {self.token}",
                                              "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())

    def _assoc_ids(self, from_id, to_type):
        ids, after = [], None
        while True:
            q = f"/crm/v4/objects/{ASSIGNMENT_OBJECT}/{from_id}/associations/{to_type}?limit=500"
            res = self._req("GET", q + (f"&after={after}" if after else ""))
            ids += [str(x["toObjectId"]) for x in res.get("results", [])]
            after = res.get("paging", {}).get("next", {}).get("after")
            if not after:
                return ids

    def _batch_read(self, obj, ids, props):
        out = []
        for i in range(0, len(ids), 100):
            res = self._req("POST", f"/crm/v3/objects/{obj}/batch/read",
                            {"inputs": [{"id": x} for x in ids[i:i + 100]], "properties": props})
            out += res.get("results", [])
        return out

    TENANT_BROKER_CONTACT = 475          # deal -> contact label "Tenant/Buyer Broker"
    TENANT_BROKER_COMPANY = (478, 76)    # deal -> company "Tenant/Buyer Broker", "Outside Brokerage Firm"

    def _assoc(self, obj, rec_id, to_type):
        res = self._req("GET", f"/crm/v4/objects/{obj}/{rec_id}/associations/{to_type}?limit=100")
        return [(str(x["toObjectId"]), {t.get("typeId") for t in x.get("associationTypes", [])})
                for x in res.get("results", [])]

    def _deal_contact(self, deal):
        """Tenant/buyer broker as {name, company}; fallback to the outside_broker property."""
        people = [i for i, types in self._assoc("deals", deal["id"], "contacts") if self.TENANT_BROKER_CONTACT in types]
        firms = [i for i, types in self._assoc("deals", deal["id"], "companies") if types & set(self.TENANT_BROKER_COMPANY)]
        name = company = None
        if people:
            c = self._batch_read("contacts", people[:1], ["firstname", "lastname", "company"])[0]["properties"]
            name = " ".join(x for x in (c.get("firstname"), c.get("lastname")) if x) or None
            company = c.get("company")
        if firms:
            company = self._batch_read("companies", firms[:1], ["name"])[0]["properties"].get("name") or company
        if not (name or company) and deal["properties"].get("outside_broker"):
            return {"name": None, "company": deal["properties"]["outside_broker"]}
        return {"name": name, "company": company} if (name or company) else None

    def _lead_contact(self, lead):
        cid = lead["properties"].get("hs_primary_contact_id")
        if not cid:
            return None
        c = self._batch_read("contacts", [cid], ["firstname", "lastname", "company"])[0]["properties"]
        return {"name": " ".join(x for x in (c.get("firstname"), c.get("lastname")) if x) or None,
                "company": c.get("company")}

    def _pipelines(self, obj):
        res = self._req("GET", f"/crm/v3/pipelines/{obj}")
        order, labels = {}, {}
        for p in res.get("results", []):
            stages = sorted(p["stages"], key=lambda s: s["displayOrder"])
            order[p["id"]] = [s["id"] for s in stages]
            labels.update({s["id"]: s["label"] for s in stages})
        return order, labels

    def fetch(self, building, config):
        bid = building["hubspot_id"]
        dprops = sorted(set(config.get("deals", {}).get("properties", [])) |
                        {"dealname", "dealstage", "pipeline", "closedate", "hubspot_owner_id",
                         "notes_last_updated", "hs_v2_date_entered_current_stage", "hs_lastmodifieddate", "outside_broker"})
        lprops = sorted(set(config.get("leads", {}).get("properties", [])) |
                        {"hs_lead_name", "hs_pipeline", "hs_pipeline_stage", "hs_createdate",
                         "hubspot_owner_id", "hs_primary_contact_id", "hs_v2_date_entered_current_stage"})
        deals = self._batch_read("deals", self._assoc_ids(bid, "deals"), dprops)
        leads = self._batch_read("leads", self._assoc_ids(bid, "leads"), lprops) \
            if config.get("leads", {}).get("include", True) else []
        dorder, dlabels = self._pipelines("deals")
        lorder, llabels = self._pipelines("leads")
        dcontacts = {d["id"]: self._deal_contact(d) for d in deals}
        lcontacts = {l["id"]: self._lead_contact(l) for l in leads}
        main = next(iter(config.get("deals", {}).get("pipelines", {}) or {}), "102806171")
        return {
            "deals": [{"id": d["id"], "properties": d["properties"], "contact": dcontacts.get(d["id"]),
                       "stageEnteredAt": d["properties"].get("hs_v2_date_entered_current_stage")} for d in deals],
            "leads": [{"id": l["id"], "properties": l["properties"], "contact": lcontacts.get(l["id"]),
                       "stageEnteredAt": l["properties"].get("hs_v2_date_entered_current_stage")} for l in leads],
            "dealStageOrder": dorder.get(main, []),
            "leadStageOrder": [s for p in lorder.values() for s in p],
            "stageLabels": {**dlabels, **llabels},
            "comments": {},
        }
