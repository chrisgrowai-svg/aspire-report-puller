# Office activity report rules (DRAFT v2, not approved as config)

The authority is Chris's guide, `report-puller/guides/OFFICE-REPORT-GUIDE-2026-12-09.md`. This page is the short version Claude reads on each pull; config.json holds the structured parts. Hard rules, page layout and last-report state live in the engine.

## Placement (check every active deal, every pull)
- Touring with a proposal sent or requested → Proposals. Proposals with an amendment or lease drafted, requested or sent → In Leases / Legal. "On hold" → Idle.
- Show it where it belongs and propose the stage change. If HubSpot already moved it, follow HubSpot. Before a move to Proposals, suite and SF must be filled, or ask.
- Just executed: stays in its section with a new top line "MM/DD/YY - Amendment fully executed." (or "Lease"). No move to Closed.
- Dead: newest 3. Top line must be the reason; find it in email. Closed: newest 3, one line only. Dead, Closed and Idle rows are frozen.

## Cells
- Contact: Name over Firm. Tenant rep first; tenant's own contact only if they came direct.
- Renewal: Size Range = SF. Expansion: Size Range = SF added, SF = total after. "5,000" or "2,000 - 3,000", never "Up to". Suite "N/A".
- Empty deal: never blank. Search email by deal name, tenant rep and address, propose the cells; ask if still unknown.

## New comment lines
- Read all email since the deal's newest dated comment; read the newest message in full. One new line per active deal, dated the day it happened, with proof (date, from, to, subject).
- Check Sent first (DocuSign and Vekeno too). Never "awaiting" something already sent. Check From/To before the verb.
- Nothing new, last update within 7 days: today's date, where it stands ("Awaiting ...").
- Last update over 7 days: waiting on them → "Sent a follow-up to TREP." (direct deal: "Sent a follow-up."), marked a judgment call "no update since MM/DD", plus an Action item with a copy-ready reply ("Hello, is there any update here? Thanks."). If we owe the next step, write a where-it-stands line instead.
- "Fully executed" only with the executed copy. Existing lines keep their date and wording, except a proposed short version of one long, numbers-heavy line.

## Style
- `MM/DD/YY - Sentence.` 3 to 6 words, one fact, ends with a period. Semicolon may join two short clauses.
- No subject when Aspire acts ("Sent TREP a proposal."). Name the subject otherwise ("Tenant requested an amendment.").
- TREP, TREP's, Tenant, ownership, landlord's counsel, follow-up. "Requested", never "asked". Any flyer, brochure or plan → "Sent initial info."
- Name Vekeno, Jackson Walker, Winstead, Textron; Brad when he acted; suite and building (Suite 570, Two Chasewood, 1CW).
- Good: "Received TREP's counter proposal." "Toured Tenant; awaiting feedback." "Awaiting amendment draft from Vekeno." Dead: "Tenant is in leases elsewhere."
- Avoid: bare "T", "Waiting feedback", run-ons, missing periods, wrong years.

## Leads
- Live HubSpot stage; no follow-ups or stage proposals on a pull.
- Name: business, else "Undisclosed {type}", else "Undisclosed". Never a person, brokerage, TBD or brackets.
- HubSpot first (lead card, then linked contact and company, whose email history lives on the contact). Email only for gaps, searched by the contact's address and name.
- Size blank → from email and propose, else TBD and flag. Source blank → "Broker" if a TREP brought it, else TBD and flag.
- An existing tenant is not a lead.
