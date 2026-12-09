"""Load buildings.json and per-type config files, and lint configs against PLUGIN-FORMAT v1.1."""
import json
import os
from pathlib import Path

ROOT = Path(os.environ.get("REPORT_PULLER_ROOT", Path(__file__).resolve().parents[2]))

ENGINE_COLUMNS = {"stage", "lastActivity", "comment", "comments", "use", "saleOrLease", "contact"}

TOP_KEYS = {"type", "version", "status", "appliesTo", "deals", "leads", "outlook", "categories",
            "layout", "comments", "idle", "placementByComments", "cells", "actionItems", "sections", "totals", "checks", "proposedHubSpotChanges"}
DEAL_KEYS = {"pipelines", "ignorePipelines", "properties", "fieldMap", "split", "valueMap", "staleAfterDays"}
LEAD_KEYS = {"include", "pipelines", "listStages", "countOnlyStages", "excludeStages", "properties",
             "fieldMap", "dedupeBy", "valueMap", "staleAfterDays", "hiddenStages"}
SECTION_KEYS = {"id", "title", "source", "stages", "splitGroup", "period", "groupBy", "columns",
                "columnLabels", "sort", "audience", "lookbackDays", "maxRows", "frozen",
                "alwaysIncludeNewSinceLastReport", "commentOverride"}
SOURCES = {"deals", "leads", "outlook", "metrics", "dataGaps"}
PERIODS = {"open", "changedInPeriod", "closedInPeriod", "createdInPeriod"}


def load_buildings():
    return json.loads((ROOT / "buildings.json").read_text())["buildings"]


def load_building(building_id):
    for b in load_buildings():
        if b["hubspot_id"] == str(building_id) or b["name"].lower() == str(building_id).lower():
            return b
    raise KeyError(f"Building {building_id!r} is not in buildings.json")


def load_type_config(asset_type):
    path = ROOT / "types" / asset_type / "config.json"
    if not path.exists():
        raise FileNotFoundError(f"No config for property type {asset_type!r} at {path}")
    return json.loads(path.read_text())


def lint_config(cfg):
    """Return a list of (level, message). ERROR means the engine can't run this config."""
    out = []
    err = lambda m: out.append(("ERROR", m))
    warn = lambda m: out.append(("WARN", m))
    for k in cfg:
        if k not in TOP_KEYS and not k.startswith("_") and k not in ("basedOn",):
            warn(f"unknown top-level key {k!r} (ignored)")
    deals, leads = cfg.get("deals", {}), cfg.get("leads", {})
    for k in deals:
        if k not in DEAL_KEYS:
            warn(f"deals.{k} is not a v1.1 field (ignored)")
    for k in leads:
        if k not in LEAD_KEYS and not k.startswith("_"):
            warn(f"leads.{k} is not a v1.1 field (ignored)")
    for block, name in ((deals.get("pipelines", {}), "deals.pipelines"),
                        (leads.get("pipelines", {}), "leads.pipelines")):
        if isinstance(block, list):
            warn(f"{name} is a list; use an {{id: label}} map")
    for key in ("listStages", "countOnlyStages", "excludeStages"):
        stages = leads.get(key, {})
        ids = stages if isinstance(stages, list) else list(stages)
        for s in ids:
            if not str(s).replace("-", "").isalnum() or " " in str(s):
                err(f"leads.{key} has {s!r}, which looks like a label; key stages by HubSpot id")
    split = deals.get("split")
    split_groups = set((split or {}).get("groups", {}))
    if split and split.get("unknownGoesTo") not in ({"flag"} | split_groups):
        err(f"deals.split.unknownGoesTo must be 'flag' or one of {sorted(split_groups)}")
    deal_cols = set(deals.get("fieldMap", {})) | ENGINE_COLUMNS
    lead_cols = set(leads.get("fieldMap", {})) | ENGINE_COLUMNS
    ids = set()
    for s in cfg.get("sections", []):
        sid = s.get("id", "?")
        if sid in ids:
            err(f"section id {sid!r} is used twice")
        ids.add(sid)
        for k in s:
            if k not in SECTION_KEYS and not k.startswith("_"):
                warn(f"section {sid}: unknown key {k!r} (ignored)")
        src = s.get("source")
        if src not in SOURCES:
            err(f"section {sid}: source must be one of {sorted(SOURCES)}")
        if s.get("period", "open") not in PERIODS and src in ("deals", "leads"):
            err(f"section {sid}: period {s.get('period')!r} is not one of {sorted(PERIODS)}")
        if s.get("audience", "landlord") not in ("landlord", "broker"):
            err(f"section {sid}: audience must be landlord or broker")
        if s.get("splitGroup") and s["splitGroup"] not in split_groups:
            err(f"section {sid}: splitGroup {s['splitGroup']!r} is not in deals.split.groups")
        allowed = deal_cols if src == "deals" else lead_cols if src == "leads" else None
        if allowed:
            for c in s.get("columns", []):
                if c not in allowed:
                    err(f"section {sid}: column {c!r} is not in {src}.fieldMap or the engine columns")
        if src == "deals" and not s.get("stages"):
            err(f"section {sid}: deal sections need stages")
    for t in cfg.get("totals", []) or []:
        if t.get("from") not in ids:
            err(f"total {t.get('id')}: from {t.get('from')!r} is not a section id")
        if not (t.get("count") or t.get("sum")):
            err(f"total {t.get('id')}: needs 'sum' or 'count': true")
    return out


def lint_all():
    results = {}
    for d in sorted((ROOT / "types").iterdir()):
        if (d / "config.json").exists():
            try:
                results[d.name] = lint_config(json.loads((d / "config.json").read_text()))
            except json.JSONDecodeError as e:
                results[d.name] = [("ERROR", f"config.json does not parse: {e}")]
    return results
