"""Turn raw records + a type config into report JSON. Pure function: no network, no files.

Raw input (from a source in sources.py):
  {
    "deals": [{"id", "properties": {...}, "contact": {"name", "company"} | None, "stageEnteredAt": iso}],
    "leads": [same shape],
    "dealStageOrder": [stage ids in pipeline order], "leadStageOrder": [...],
    "stageLabels": {stage id: label},
    "comments": {record id: "comment line"}       # written by Claude, optional
  }
"""
import re
from datetime import date, datetime, timedelta

DEFAULT_LABELS = {
    "dealName": "Deal Name", "leadName": "Lead Name", "name": "Lead Name", "sizeRange": "Size Range",
    "leadSizeRange": "Size Range", "transactionType": "Transaction Type", "suite": "Suite",
    "sf": "Square Feet", "contact": "Contact", "comment": "Comments", "comments": "Comments",
    "stage": "Stage", "source": "Source", "leadSource": "Source", "lastActivity": "Latest Activity",
    "use": "Intended Use", "saleOrLease": "Sale / Lease", "closeDate": "Close Date",
    "closingDate": "Scheduled Closing", "date": "Date",
}


def _label(key, section):
    if key in section.get("columnLabels", {}):
        return section["columnLabels"][key]
    if key in DEFAULT_LABELS:
        return DEFAULT_LABELS[key]
    return re.sub(r"(?<!^)(?=[A-Z])", " ", key).title()


def _date(v):
    if not v:
        return None
    if isinstance(v, (date, datetime)):
        return v.date() if isinstance(v, datetime) else v
    s = str(v)
    if s.isdigit():  # epoch ms
        return datetime.utcfromtimestamp(int(s) / 1000).date()
    return datetime.fromisoformat(s.replace("Z", "+00:00")[:25]).date()


def _keys(m):
    return list(m) if isinstance(m, dict) else list(m or [])


def _split_group(props, split):
    if not split:
        return None
    val = (props.get(split["property"]) or "").strip()
    for g, values in split["groups"].items():
        if val in values:
            return g
    return split.get("unknownGoesTo", "flag")


def _use(name, cats):
    if not cats:
        return None
    if cats.get("from") == "nameSuffix" or cats.get("source") == "nameSuffix":
        m = re.split(r"\s+[-–]\s*", name or "", maxsplit=1)
        if len(m) == 2 and m[1].strip():
            return re.sub(r"\s*(developer|buyer|user)\s*$", "", m[1].strip(), flags=re.I).strip() or m[1].strip()
        return None
    low = (name or "").lower()
    for group, words in cats.get("map", {}).items():
        if any(w in low for w in words):
            return group
    return None


def _value(rec, col, block, raw, cats, stage_labels):
    p = rec["properties"]
    if col == "stage":
        sid = p.get("dealstage") or p.get("hs_pipeline_stage")
        return (stage_labels.get(sid) or sid or "").strip()
    if col == "contact":
        c = rec.get("contact") or {}
        return "\n".join(x for x in (c.get("name"), c.get("company")) if x) or None
    if col in ("comment", "comments"):
        return raw.get("comments", {}).get(str(rec["id"]))
    if col == "lastActivity":
        d = _date(p.get("notes_last_updated") or p.get("hs_lastmodifieddate"))
        return d.isoformat() if d else None
    if col == "use":
        name = p.get("dealname") or p.get("hs_lead_name")
        return _use(name, cats)
    if col == "saleOrLease":
        return rec.get("_group")
    prop = block.get("fieldMap", {}).get(col)
    v = p.get(prop) if prop else None
    if col in ("name", "leadName", "dealName", "buyer", "tenant") and cats and cats.get("from") == "nameSuffix" and v:
        v = re.split(r"\s+[-–]\s*", v, maxsplit=1)[0].strip()
    vm = block.get("valueMap", {}).get(col) or block.get("valueMap", {}).get(prop, {})
    return vm.get(v, v)


def _in_period(rec, period, start, end):
    p = rec["properties"]
    if period in (None, "open"):
        return True
    d = {"changedInPeriod": rec.get("stageEnteredAt"),
         "closedInPeriod": p.get("closedate"),
         "createdInPeriod": p.get("hs_createdate") or p.get("createdate")}[period]
    d = _date(d)
    return d is not None and start <= d <= end


def _sort(rows, keys, order):
    for k in reversed(keys or []):
        desc = k.startswith("-")
        k = k.lstrip("-")
        if k == "stageOrder":
            keyf = lambda r: order.index(r["_stage"]) if r["_stage"] in order else 999
        else:
            keyf = lambda r, k=k: (r.get(k) is None, r.get(k) if not isinstance(r.get(k), str) else r.get(k).lower())
        rows.sort(key=keyf, reverse=desc)
    return rows


def _dedupe(recs, prop, order):
    best = {}
    for r in recs:
        key = r["properties"].get(prop) or f"_none_{r['id']}"
        rank = order.index(r["_stage"]) if r["_stage"] in order else -1
        if key not in best or rank > best[key][0]:
            best[key] = (rank, r)
    return [r for _, r in best.values()]


def _fmt_size(v):
    """'5000' -> '5,000'; '2000-3000' -> '2,000 - 3,000'; drops 'Up to'."""
    if v in (None, ""):
        return v
    s = re.sub(r"(?i)^\s*up to\s*", "", str(v))
    nums = re.findall(r"\d[\d,]*(?:\.\d+)?", s)
    if not nums or len(nums) > 2:
        return v
    f = lambda n: f"{float(n.replace(',', '')):,.0f}"
    return " - ".join(f(n) for n in nums)


def _format_cells(row, rec, cells):
    """Office-style cell rules, turned on by config "cells" (guide section 4)."""
    if not cells:
        return row
    for k in ("sizeRange", "leadSizeRange", "sf"):
        if k in row:
            row[k] = _fmt_size(row[k])
    if cells.get("suiteNA") and str(row.get("suite") or "").strip().upper() in ("NA", "N/A"):
        row["suite"] = cells["suiteNA"]
    ttype = (rec["properties"].get("transaction_type_2") or "").lower()
    if cells.get("renewalSizeRangeEqualsSf") and ttype == "renewal" and row.get("sf") and "sizeRange" in row:
        row["sizeRange"] = row["sf"]
    return row


def build_report(building, cfg, raw, as_of, period_days=None):
    end = _date(as_of)
    days = period_days or cfg.get("outlook", {}).get("lookbackDays", 30)
    start = end - timedelta(days=days)
    deals_cfg, leads_cfg = cfg.get("deals", {}), cfg.get("leads", {})
    cats = cfg.get("categories")
    labels = raw.get("stageLabels", {})
    layout = {"hideEmptySections": True, "blankText": "TBD", **cfg.get("layout", {})}
    ignore = set(_keys(deals_cfg.get("ignorePipelines")))
    pipelines = set(_keys(deals_cfg.get("pipelines")))

    deals = []
    for d in raw.get("deals", []):
        p = d["properties"]
        if p.get("pipeline") in ignore or (pipelines and p.get("pipeline") not in pipelines):
            continue
        d = dict(d, _stage=p.get("dealstage"), _group=_split_group(p, deals_cfg.get("split")))
        deals.append(d)

    leads = []
    exclude = set(_keys(leads_cfg.get("excludeStages")))
    count_only = set(_keys(leads_cfg.get("countOnlyStages")))
    listed = set(_keys(leads_cfg.get("listStages")))
    for l in raw.get("leads", []) if leads_cfg.get("include", True) else []:
        sid = l["properties"].get("hs_pipeline_stage")
        if sid in exclude:
            continue
        leads.append(dict(l, _stage=sid))
    lead_order = raw.get("leadStageOrder", [])
    if leads_cfg.get("dedupeBy"):
        leads = _dedupe(leads, leads_cfg["dedupeBy"], lead_order)
    lead_counts = {}
    for l in leads:
        if l["_stage"] in count_only:
            lbl = labels.get(l["_stage"], l["_stage"]).strip()
            lead_counts[lbl] = lead_counts.get(lbl, 0) + 1
    hidden = set(_keys(leads_cfg.get("hiddenStages")))
    listed_leads = [l for l in leads if l["_stage"] not in count_only
                    and (not listed or l["_stage"] in listed or l["_stage"] in hidden)]

    report = {
        "schema": "activity-report/1",
        "building": {k: building.get(k) for k in ("hubspot_id", "name", "assetType", "address", "facts")},
        "type": cfg.get("type"), "configVersion": cfg.get("version"), "configStatus": cfg.get("status"),
        "asOf": end.isoformat(), "period": {"start": start.isoformat(), "end": end.isoformat()},
        "title": f"{building['name']} – Activity Report",
        "layout": layout, "sections": [], "totals": [], "leadCountsOnly": lead_counts,
        "dataGaps": [], "proposedChanges": [], "checks": [],
    }

    if deals_cfg.get("split", {}).get("unknownGoesTo") == "flag":
        for d in deals:
            if d["_group"] == "flag":
                report["dataGaps"].append({"recordType": "deal", "id": d["id"], "name": d["properties"].get("dealname"),
                                           "issue": f"{deals_cfg['split']['property']} is blank, so sale vs lease is unknown"})

    placed = set()
    for s in cfg.get("sections", []):
        src = s.get("source")
        sec = {"id": s["id"], "title": s["title"], "source": src, "audience": s.get("audience", "landlord"),
               "columns": [{"key": c, "label": _label(c, s)} for c in s.get("columns", [])], "rows": []}
        if src in ("deals", "leads"):
            recs = deals if src == "deals" else listed_leads
            block = deals_cfg if src == "deals" else leads_cfg
            stages = set(_keys(s.get("stages")))
            order = raw.get("dealStageOrder" if src == "deals" else "leadStageOrder", [])
            pick = [r for r in recs
                    if (not stages or r["_stage"] in stages)
                    and (not s.get("splitGroup") or r.get("_group") == s["splitGroup"])
                    and _in_period(r, s.get("period"),
                                   end - timedelta(days=s["lookbackDays"]) if s.get("lookbackDays") else start, end)]
            rows = []
            for r in pick:
                row = {"_id": str(r["id"]), "_stage": r["_stage"], "stageEnteredDate": r.get("stageEnteredAt")}
                if src == "leads" and r["_stage"] in hidden:
                    row["_hidden"] = True
                for c in s.get("columns", []):
                    row[c] = _value(r, c, block, raw, cats, labels)
                for k in (s.get("sort") or []):
                    k = k.lstrip("-")
                    if k in ("stageEntered", "stageEnteredDate"):
                        row[k] = r.get("stageEnteredAt")
                    elif k in ("createdate", "date") and k not in row:
                        row[k] = r["properties"].get("hs_createdate") or r["properties"].get("createdate")
                    elif k in ("closeDate", "closingDate") and k not in row:
                        row[k] = r["properties"].get(block.get("fieldMap", {}).get(k) or "closedate")
                    elif k not in row and k != "stageOrder":
                        row[k] = _value(r, k, block, raw, cats, labels) if k in block.get("fieldMap", {}) or k in ("lastActivity",) else r["properties"].get(k)
                rows.append(row)
                placed.add(str(r["id"]))
            rows = [_format_cells(row, r, cfg.get("cells")) for row, r in zip(rows, pick)]
            sec["rows"] = _sort(rows, s.get("sort"), order)
            if s.get("maxRows"):
                sec["rows"] = sec["rows"][: s["maxRows"]]
            if s.get("groupBy"):
                sec["groupBy"] = s["groupBy"]
        report["sections"].append(sec)

    by_id = {s["id"]: s for s in report["sections"]}
    for t in cfg.get("totals", []) or []:
        rows = by_id.get(t["from"], {}).get("rows", [])
        if t.get("count"):
            val = len(rows)
        else:
            val = 0
            for r in rows:
                try:
                    val += float(str(r.get(t["sum"]) or 0).replace(",", ""))
                except ValueError:
                    pass
        report["totals"].append({"id": t["id"], "label": t.get("label", t["id"]), "value": val})

    for d in deals:
        if str(d["id"]) not in placed and d["_stage"] not in {"187742598", "187742599"}:
            report["checks"].append({"id": "deal_not_placed", "level": "WARN",
                                     "message": f"Open deal {d['properties'].get('dealname')!r} ({d['id']}) in stage "
                                                f"{labels.get(d['_stage'], d['_stage'])!r} fits no section"})
    return report
