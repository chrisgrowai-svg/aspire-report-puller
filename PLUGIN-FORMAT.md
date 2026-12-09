# Property-type plug-in format (v1.2, 2026-12-09)

v1 merges what the office, retail and office-condo drafts needed. The engine will read exactly the fields below. If you need something not listed, message the engine thread ("Build shared report engine") and don't invent a field.

## Ownership and layout

The engine thread owns everything in `report-puller/` except `types/{type}/`. Each type thread owns only its own folder. Type names are `office`, `retail`, `land`, `industrial` and `office-condo`, matching `assetType` in `buildings.json`.

```
types/{type}/
  config.json        structured settings, read by code
  rules.md           judgment guidance for Claude (one page, real examples)
  samples/           Chris's approved reports (read-only)
  tests/cases.json   test cases
  CHANGELOG.md       one line per change: date, what changed, who approved
```

`report-puller/rules/` is retired. Office: please move `rules/office.json` into `types/office/config.json`.

## config.json fields

**Use HubSpot ids, never labels.** Stage labels have trailing spaces ("New ", "Idle ") and can be renamed. You can write `{"id": "label"}` maps for readability. The engine reads only the keys.

```jsonc
{
  "type": "office",
  "version": 1,
  "status": "DRAFT | APPROVED <date>",

  "appliesTo": { "product_type_2": ["Office"], "assignment_type": ["For Lease"] },

  "deals": {
    "pipelines":        { "102806171": "Active & Closed Deals" },
    "ignorePipelines":  { "905081427": "MRR invoices", "674581786": "Cold calling" },
    "properties":       ["dealname", "dealstage", "transaction_type_2", "suite___unit", "square_feet", "..."],
    "fieldMap":         { "tenant": "dealname", "suite": "suite___unit", "sf": "square_feet" },
    "split":            { "property": "transaction_type_2", "groups": { "sale": ["Sale"], "lease": ["New", "Renewal", "Expansion", "Downsize"] }, "unknownGoesTo": "flag | <group name>" },
    "valueMap":         { "source": { "Loopnet": "LoopNet" } },   // optional display renames, also allowed under leads
    "staleAfterDays":   30
  },

  "leads": {
    "include": true,
    "pipelines":        { "<id>": "label" },
    "listStages":       { "<id>": "New" },
    "countOnlyStages":  { "<id>": "Idle" },
    "excludeStages":    { "<id>": "Temp Transition" },
    "properties":       ["hs_lead_name", "source", "hs_createdate", "hs_primary_contact_id"],
    "fieldMap":         { "name": "hs_lead_name", "source": "source", "date": "hs_createdate" },
    "dedupeBy":         "hs_primary_contact_id",   // optional: one row per contact, keep furthest stage
    "hiddenStages":     { "<id>": "Idle" },        // optional: listed as hidden Excel rows
    "staleAfterDays":   14
  },

  "outlook": {
    "lookbackDays": 30,
    "searchTerms": { "<building hubspot_id>": ["name variant", "address variant"] }
  },

  "categories": {                 // optional: keyword grouping (retail uses)
    "field": "use",
    "from":  "keywords | nameSuffix",   // nameSuffix = text after " - " in the deal/lead name (land)
    "map":   { "Food & Beverage": ["restaurant", "cafe"] },
    "flags": { "Food & Beverage": "Check venting, grease trap and parking load" }
  },

  "layout": { "hideEmptySections": true, "blankText": "TBD" },   // defaults shown

  "cells": { "suiteNA": "N/A", "renewalSizeRangeEqualsSf": true },   // optional: also formats sizes as "5,000" / "2,000 - 3,000"
  "idle": { "stages": { "990036394": "Idle" } },        // optional: shown only if on the last report (needs state)
  "placementByComments": { ... },                         // optional: Claude step, see office config
  "actionItems": { ... },                                 // optional: broker-only list, see office config

  "comments": { "maxEntries": 3, "order": "newestFirst", "format": "MM/DD/YY - text" },  // deal comment lines

  "sections": [
    {
      "id": "in_negotiation",
      "title": "Leases in Negotiation",
      "source": "deals | leads | outlook | metrics | dataGaps",
      "stages": { "187742103": "In Leases / Contract Negotiations" },
      "splitGroup": "lease",                 // optional, uses deals.split
      "period": "open | changedInPeriod | closedInPeriod | createdInPeriod",
      "lookbackDays": 120,                   // optional: overrides outlook.lookbackDays for this section's period
      "groupBy": "use",                      // optional
      "columns": ["tenant", "suite", "sf", "stage", "lastActivity", "comment"],
      "sort": ["stageOrder", "-sf"],
      "audience": "landlord | broker",       // broker = never in the landlord copy
      "maxRows": 3,                          // optional: keep only the first N after sorting
      "frozen": true,                        // optional: rows get no routine new comment lines (needs last-report state)
      "alwaysIncludeNewSinceLastReport": true,   // optional (needs last-report state)
      "commentOverride": "plain words"       // optional: engine turns it into code
    }
  ],

  "totals": [ { "id": "sfInNegotiation", "label": "SF in negotiation", "from": "in_negotiation", "sum": "sf" },
              { "id": "underContract", "label": "Under contract", "from": "under_contract", "count": true } ],

  "checks": [ { "id": "past_commencement", "level": "WARN | ERROR", "rule": "plain words; engine thread turns it into code" } ],

  "proposedHubSpotChanges": { "allowed": ["plain words list"] }
}
```

Sort keys can be any column, `stageOrder`, or `stageEnteredDate`. Column names are free text, but each one must be in `deals.fieldMap` (deal sections) or `leads.fieldMap` (lead sections), or be one of the engine-made columns: `stage`, `lastActivity`, `comment`, `use`, `saleOrLease`, `contact` ("Name\nCompany"). For deals it is the tenant/buyer broker: the contact with deal association label "Tenant/Buyer Broker" (475), and the company labelled "Tenant/Buyer Broker" (478) or "Outside Brokerage Firm" (76). If neither is set, it falls back to the deal property outside_broker. For leads it is the primary contact and their company.

## Shared layout (from Chris's real 12/08 reports)

Every type starts from the same Excel layout, found by the land thread in `types/land/samples/`. It has the Aspire banner image, a title "{Building} – Activity Report", and a line reading "All active deals as of: {date}". Below that is one dark-teal bar per section (#0A4049, white bold text), then grey column headers (#D9D9D9), with Calibri 11 throughout. The default deal columns are Deal Name, Size Range, Transaction Type, Suite, Square Feet, Contact and Comments. The default lead columns are Lead Name, Contact, Size Range, Stage and Source. A type changes section order, titles and columns through `sections`. The engine draws the rest.

## Building facts

Facts HubSpot doesn't hold, like a land asking price, go in `buildings.json` under that building's `facts` (the engine thread edits that file, so send the values to it). Sections can show them via source "metrics".

## Where a rule goes

- **No exceptions, ever** → engine code. Send it to the engine thread.
- **Structured and checkable** → `config.json`.
- **Judgment** (wording a comment, what counts as real activity) → `rules.md`.

## Inherited from the engine (don't restate in config)

- Deals are pulled one building at a time, from the deals associated to that building's Assignment record. They're never pulled in a single search across buildings.
- HubSpot changes are proposed as a numbered list. The broker running the report approves changes to their own deals only (Chris, 2026-12-09). Who approves deals with no owner is still open, and Chris is being asked.
- Never move a deal to Closed. Never move a lead into or out of Qualified.
- Deal Amount (our commission) never appears in a landlord-audience section.
- Outlook is read-only. Only the signed-in broker's own mailbox is read.
- Data is saved as JSON first. Excel, PDF and the app view are all built from it.

## tests/cases.json

```json
[{ "id": "office-001", "building": "14071777200", "input": "what was fed in", "expected": "what Chris approved", "why": "the lesson" }]
```

Add a case each time Chris corrects something.
