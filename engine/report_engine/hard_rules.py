"""Rules with zero exceptions. Every property type gets these; no config can turn them off.

1. Never move a deal to Closed (any pipeline's Closed stage).
2. Never move a lead into or out of Qualified.
3. A broker may approve changes only on deals/leads they own (Chris, 2026-12-09).
   Ownerless records: pending Chris's answer, so they are blocked for now.
4. Deal Amount (our commission) never appears in a landlord-audience section.
5. Outlook is read-only: no proposed change may target email.
"""

CLOSED_DEAL_STAGES = {"187742598", "1371558821", "190384445", "closedwon", "1330563164", "1331049237"}
# Lead stages whose HubSpot state is QUALIFIED (all lead pipelines, read 2026-12-09). Label match is the backstop.
QUALIFIED_LEAD_STAGES = {"qualified-stage-id", "1296150643", "1316739229", "1366108598", "1411200159", "1411200390"}
COMMISSION_PROPS = {"amount", "amount_in_home_currency", "hs_tcv", "hs_acv"}
COMMISSION_COLUMNS = {"amount", "commission", "fee"}


def _is_qualified(stage_id, labels):
    return stage_id in QUALIFIED_LEAD_STAGES or (labels.get(stage_id, "") or "").strip().lower() == "qualified"


def check_proposed_changes(changes, runner_owner_id, stage_labels=None):
    """Split proposed HubSpot changes into (allowed, blocked). Each blocked item carries a reason."""
    labels = stage_labels or {}
    allowed, blocked = [], []
    for c in changes:
        reason = None
        obj, prop = c.get("objectType"), c.get("property")
        if obj in ("email", "outlook"):
            reason = "Outlook is read-only"
        elif obj == "deal" and prop == "dealstage" and str(c.get("to")) in CLOSED_DEAL_STAGES:
            reason = "never move a deal to Closed"
        elif obj == "lead" and prop == "hs_pipeline_stage" and (
                _is_qualified(str(c.get("to")), labels) or _is_qualified(str(c.get("from")), labels)):
            reason = "never move a lead into or out of Qualified"
        elif not c.get("ownerId"):
            reason = "record has no owner; who approves these is waiting on Chris"
        elif str(c.get("ownerId")) != str(runner_owner_id):
            reason = "brokers approve changes on their own records only"
        (blocked if reason else allowed).append(dict(c, blockedReason=reason) if reason else c)
    return allowed, blocked


def check_report(report):
    """Checks on a built report. Returns a list of {id, level, message}."""
    out = []
    for s in report.get("sections", []):
        if s.get("audience") != "landlord":
            continue
        for col in s.get("columns", []):
            if col["key"].lower() in COMMISSION_COLUMNS or col["key"].lower() in COMMISSION_PROPS:
                out.append({"id": "commission_in_landlord_copy", "level": "ERROR",
                            "message": f"Section {s['title']!r} shows {col['label']!r}; commission never goes to the landlord"})
    for c in report.get("proposedChanges", []):
        if c.get("objectType") == "deal" and c.get("property") == "dealstage" and str(c.get("to")) in CLOSED_DEAL_STAGES:
            out.append({"id": "proposes_closed", "level": "ERROR", "message": f"Change #{c.get('n')} moves a deal to Closed"})
    return out


def landlord_copy(report):
    """The report with broker-only sections, data gaps and proposed changes removed."""
    r = dict(report)
    r["sections"] = [s for s in report["sections"] if s.get("audience") == "landlord"]
    for k in ("dataGaps", "proposedChanges", "checks"):
        r[k] = []
    return r
