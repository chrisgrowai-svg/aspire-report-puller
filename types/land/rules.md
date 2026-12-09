# Land activity report: judgment rules (DRAFT v1, 2026-12-09)

Land listings are **for sale**, so the report reads like a buyer pipeline, not a leasing report. Structured settings live in `config.json`; this page is only for judgment.

1. **No lease words.** No Suite, Square Feet per deal, Renewals, or "In Leases". Say Buyer, Offer, Contract, Site visit.
2. **Intended use is the most useful fact about a land buyer.** Take it from the lead or deal name suffix ("Jane Doe - Gas station Developer" → Gas station). If the name has none, look in the broker's last email with that contact; otherwise write TBD. Show the person's name without the suffix in the Lead Name column.
3. **Under-contract deals always show their dates**: scheduled closing (HubSpot "Scheduled Closing Date"), and earnest-money hard date / feasibility end if an email or note gives them. "No updates." is not enough for a deal under contract; if nothing changed, say what the next milestone is and when.
   - Good: `12/08/26 - Feasibility ongoing; EM goes hard 01/15/27. Scheduled closing 02/26/27.`
   - Bad: `No updates.`
4. **One row per person per site.** If a contact has two leads on the same site, keep the one in the furthest-along stage. The same person can appear on two different sites (for example, John Smith can be a lead on two land sites).
5. **Leads that are about to be deleted never show** (stage "Christa to Delete"). Disqualified leads don't show.
6. **Check the site facts before hand-back.** If acres and land SF in HubSpot don't agree (for example, acres of 0.0001 next to a land SF of 5), list it under "Fix in HubSpot" for the broker instead of printing it.

Comment style follows the shared engine's comment rules (date first, newest on top).
