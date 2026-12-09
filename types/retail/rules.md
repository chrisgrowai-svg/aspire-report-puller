# Retail activity report rules (DRAFT v2, not approved)

Read with config.json. Matched to Chris's Woodson's Reserve report of 2026-11-30 in samples/. Hard rules (never move a deal to Closed, never move a lead into or out of Qualified, no commission in the landlord copy, Outlook read-only) live in the engine and win over this file.

## What makes retail different
- Retail runs on inquiry volume. Woodson's had 51 lead rows and 5 deal rows on 11/30. The Leads section is most of the report.
- Every open lead is listed, nonresponsive ones included, ordered by stage (Initial Info Sent, then Responsive, then Nonresponsive). Idle and Disqualified leads are left off.
- Empty deal sections still print with their header row, so the landlord sees nothing is in Proposals rather than wondering if it was skipped.
- A blank field prints as TBD.
- Renewals get their own section, by Transaction Type = Renewal.

## Comments (deal Comments field)
- Dated lines, newest first: "MM/DD/YY - what happened." Keep earlier lines below.
- Real examples from the 11/30 report:
  - "04/08/26 - Sent a follow up email." then "03/30/26 - Toured Tenant."
  - "06/03/26 - We have received the tenants commercial lease application."
  - "No updates." when nothing happened.
- New lines come from the broker's own email and are proposed as HubSpot changes before they print.

## Lead names
- Print the lead name as it is in HubSpot. Many are a use ("Dental Office", "Indoor Playground"), which is what the landlord wants to see.
