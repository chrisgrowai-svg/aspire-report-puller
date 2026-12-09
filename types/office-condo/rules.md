# Office condo: judgment rules (DRAFT v0, 2026-12-09)

Office condos are sold and leased unit by unit, so buyers and tenants share the same stage bars and the Transaction Type column tells them apart. The layout is the shared one from the approved 12/08 reports. Structured settings live in config.json; this page is only for judgment calls. Hard rules (never move to Closed, etc.) are in the engine and apply here too.

1. **Sale or lease comes from HubSpot, not the deal name.** Show Transaction Type as HubSpot has it: "Sale" is a buyer; New/Renewal/Expansion/Downsize is a tenant. If it's blank, don't guess. Put the deal under "Fix in HubSpot".
   - Example: a Sale deal at Under Contract - EM Hard goes in the Under Contract - EM Hard bar.
   - Example: a New (lease) deal at Touring goes under Toured - Evaluating.
2. **Under contract is the headline.** For deals in the Under Contract bars, the comment leads with what's left before closing, and the closing date if an email gives one.
3. **Name the unit when we know it** ("Bldg 12 Unit A", "7B"). Never invent a unit. "TBD" stays "TBD".
4. **Idle deals get one line, no comment.** Don't propose stage moves for them unless an email in the period shows new activity.
5. **Price wording:** the Closed bar shows sale price for sales. Our commission (Amount) never appears in the landlord copy.

Open questions for the project owner are listed in CHANGELOG.md until answered.

## Weekly email draft (proposed, waiting on the approved pick; matches the real reports in samples/)

The landlord copy for condos is a short plain email, not a table. The broker reviews it and sends it from their own Outlook. The app never sends it.

- **To:** the building owner contact from the building's private facts. Cc the deal team. Subject: "{Building} - Weekly Update".
- **Order:** greeting (owner's first name and a comma), then deals that moved (proposal sent, tour, LOI, contract), then new leads as a numbered list, then one closing line, then "Best,".
- **Lead line:** "Name, Company: needs {size} SF {timing}." Example: "{Name}, {Company}: needs under {size} SF within {timing}."
- **Deal line:** name the prospect, the unit or building, and what happened this week. Example: "This week we sent out a proposal for {prospect} on Unit {unit}."
- **Follow through:** every tour or proposal mentioned last week gets a line this week, even if it's "no response yet." An owner asked about exactly this in a real thread.
- **Quiet week:** if nothing moved, say so in one line plus any marketing numbers (unique prospects and page views from the listing sites), as in the Sierra Vista email.
- Never mention commission, other owners' units, or internal notes.
