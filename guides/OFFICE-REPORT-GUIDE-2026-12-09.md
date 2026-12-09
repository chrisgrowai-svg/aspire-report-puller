# Office activity report rules

The rules in force for office report pulls as of 2026-12-09.

## 1. Rules that are never broken

1. Nothing runs on a timer. A pull starts only when Chris asks in chat or presses the button in the app.
2. HubSpot is read-only until Chris approves. Every change is proposed in a numbered list, and only the numbers he approves are written.
3. Never move a deal to Closed. Chris does that himself.
4. Never move a lead into or out of Qualified.
5. Email, Teams and monday are read-only. Never send, draft, move or delete. Only Chris's mailbox is searched, plus Brad's Sent Items to see what went out.
6. Never send anything to Brad, a landlord or anyone outside the project.
7. Never edit a template or a file Chris uploaded. The builder copies the template into a new file.
8. Never guess. A line with no email behind it is either marked as a judgment call with the reason, or left out.
9. If HubSpot refuses a write, don't work around it. Record it as failed, with the reason, and tell Chris.
10. Never use the people or broker columns of the listing Excel.
11. When something fails, say what failed in one plain sentence.

## 2. Report format

**Page.** 11x17 landscape. Target 2 pages (Chasewood 3). The header reads "All active deals as of: {meeting date}". The report and its file name are dated the meeting day, not the pull day. Meetings are every other Wednesday, and Chris pulls the Tuesday before.

**Sections, in this order.** Empty sections are left out.
1. In Leases / Legal
2. Proposals
3. Touring (the HubSpot stage is "Toured - Evaluating", but the report title is "Touring")
4. Leads
5. Dead
6. Closed

**Deal columns.** Deal Name, Size Range, Transaction Type, Suite, Square Feet, Contact, Comments.

**Lead columns.** Lead Name, Contact, Size Range, Stage, Source.

**Look.** The PDF is printed from the built Excel with LibreOffice so it matches Chris's own printout: logo, light row lines, and a Leads block only five columns wide. The sample to match is `lessons/2026-10-27-nitya-sent.pdf`.

**Page breaks.** Page 1 must be full. It holds every deal section above Leads, with breaks before Leads and before Dead. If page 1 overflows, break at the last section that fits. With few deals, let Leads and Dead continue on page 1.

**Row height.** Every Leads row, hidden ones too, is the same height as a deal row.

## 3. Which deals show, and where

**Active deals** (In Leases / Legal, Proposals, Touring): every one shows.

**Placement follows the comments.** Check every deal on every pull:
- Touring with a proposal sent or requested belongs in Proposals.
- Proposals with an amendment or lease drafted, requested or sent belongs in In Leases / Legal.
- "On hold" means Idle.

Show the deal in the section it should be in and propose the matching HubSpot stage change. If HubSpot already moved it, follow HubSpot. Before proposing a move to Proposals, check that Suite and Square Feet are filled, because HubSpot requires both. If they aren't, ask Chris for them.

**Just executed.** The deal stays in its section with its lines, plus one new top line, "MM/DD/YY - Amendment fully executed." (or "Lease fully executed." when it was a lease). There is no stage change to Closed.

**Idle.** An Idle deal shows only if it was on Chris's last report, and it stays in the section he showed it in. Other Idle deals stay off unless Chris names them. For each one shown, add a line only if email shows something happened.

**Dead.** At most 3, the most recently Dead. A newly Dead deal pushes the oldest off. If the top line isn't a reason, find why it died in email and add that as the top line. Keep the last report's contact.

**Closed.** At most 3, the most recently closed. A deal newly Closed in HubSpot since the last report always shows. Each shows exactly one line: the date of its newest comment plus "Amendment fully executed." HubSpot's comment history is left alone. Keep the last report's contact.

**Frozen rows.** Idle, Dead and Closed deals stop getting routine new lines. Their last comments stay as they were, apart from the Idle, Dead-reason and Closed one-line rules above.

## 4. Deal cells

- **Contact** is "Name" over "Firm", as on the last report. The tenant rep and brokerage come first. Use the tenant's own contact only when the tenant reached out directly. For a new deal, use the HubSpot contact and look up the tenant rep in email.
- **Renewal** with a known size: Size Range equals Square Feet, one number.
- **Expansion:** Size Range is the area being added, and Square Feet is the total after.
- **Size format:** one number as "5,000", never "Up to 5,000". Ranges as "2,000 - 3,000" with spaces around a plain hyphen.
- **Suite** "NA" is written "N/A".
- **Empty deal** (no comments, contact or suite): never leave it blank. Search email by deal name, likely tenant rep and building address, and propose the comments, contact, suite and size. Take a suite's square footage from the fact sheet or past reports. If it's still unknown, ask Chris.
- A wrong size or square footage in HubSpot gets a proposed fix.

## 5. Comments: what to write

For every active deal, read all email since its newest dated comment (or since the last pull, if it has no dated comment) and read the newest message in full. Search by deal name, tenant company, contact and tenant rep. Then write one new line.

1. **One new line per active deal**, dated the day the event happened. The report shows the newest 3 lines.
2. **Sent first.** Check Chris's and Brad's Sent Items (and DocuSign or Vekeno sends). If something went out, it gets a line. Never write "awaiting" over something already sent.
3. **Nothing happened, last update within 7 days:** date the line today and say where the deal stands ("Awaiting ..."). Write "Sent TREP a follow-up." only if one was actually sent.
4. **Nothing happened for more than 7 days:** see section 6.
5. **No guessed milestones.** "Fully executed" only with the fully executed copy in hand. An invoice isn't proof.
6. **Check direction.** Read From and To before choosing the verb. A proposal that ownership approved is one we send.
7. **Same-day events** get one line each, ordered by the time of the email, latest on top. When the times can't be told, the order doesn't matter.
8. **Same-day reply:** if the other side answered the day we followed up, write only the reply line.
9. **Existing lines keep their HubSpot date and wording exactly.** The one exception is a long line full of specifics (rates, square-foot math, concessions). Propose a short replacement with the same date, take the wording from the line or its email, never guess the sender, and drop the amendment's number ("draft amendment", not "draft Twelfth Amendment"). The report shows the short version.
10. **Every new line carries its proof:** the date, sender, recipient and subject of the email it rests on. The only line with no email behind it is a 7-day follow-up line (section 6).

## 6. The 7-day rule and action items

This applies to active deals only. Look at the deal's newest update, meaning its newest dated comment or its newest email in either direction, whichever is later. If that is more than 7 days before the pull date:

- **Waiting on the other side, brokered deal:** the new line is "MM/DD/YY - Sent a follow-up to TREP." dated the pull day.
- **Waiting on the other side, direct deal (no tenant rep):** the new line is "MM/DD/YY - Sent a follow-up."
- **We owe the next step:** write a normal where-it-stands line, never "Sent a follow-up".

To tell brokered from direct, read the deal's type in HubSpot and check it against the contact's company. A brokerage such as JLL or Cresa means a tenant rep. A firm like an accounting practice is the tenant. If the two disagree, go with the company and say so.

A 7-day follow-up line has no email behind it by design. It is proposed like any other comment, marked as a judgment call, with the reason "no update since MM/DD". No "Sent a follow-up" line may appear without either a sent email or an action item.

Every deal caught by this rule goes on an **Action items** list in the hand-back, which the app also shows beside the report. It is not printed on the report itself. Each item says whose court it is, the last update, and what's needed. Items waiting on the other side include a copy-ready follow-up, written as a reply on the newest thread: "Hello, is there any update here? Thanks." unless the thread makes a more specific line obvious. Chris sends these himself. The line isn't flagged or re-checked later.

## 7. Comments: wording and style

- **Format:** `MM/DD/YY - Sentence.` Newest first. Always ends with a period.
- **Length:** 3 to 6 words, one fact per line. No strategy and no cross-deal context. Two short clauses can be joined with a semicolon: "Toured Tenant; awaiting feedback."
- **No subject when Aspire acts:** "Sent TREP a proposal.", never "We sent". Name the subject when someone else acts: "Tenant requested an amendment."
- **Facts only.** No selling, no adjectives. A tenant's own reason can go in quotes: Tenant wants a "newer" building.
- **Spelling:** TREP in capitals (never T-rep or Trep). Possessive is "TREP's". Tenant capitalized. "ownership" for the landlord side, and "landlord" for documents ("landlord's counsel"). "follow-up" with a hyphen.
- **"Requested", never "asked".**
- **A fact sheet, brochure, flyer or floor plans sent** is always "Sent initial info." Never name the piece.
- **Name the lawyers and contractors:** Vekeno, Jackson Walker, Winstead, Textron. Name ownership and landlord-side people when they're the holdup. Name Brad when he personally acted.
- **Name the suite and building** when it adds clarity: "Suite 570", "Two Chasewood".
- If the other side owes the next step, end with "awaiting X from Y".

**Common openings**

| Opening | Example |
|---|---|
| Awaiting | Awaiting amendment draft from Vekeno. |
| Sent | Sent TREP a proposal. |
| Received | Received TREP's counter proposal. |
| Toured | Toured Tenant; awaiting feedback. |
| Discussing | Discussing proposal with ownership. |
| Requested | Requested amendment from Vekeno. |
| Tenant | Tenant requested a lower rate. |
| Spoke with | Spoke with TREP about an early renewal. |
| scheduled | Tour scheduled for 10/6. |
| fully executed | Amendment fully executed. |

**Words by section**
- In Leases / Legal: amendment, lease, redlines, lease comments, signature, FEX, Docusign, financials.
- Proposals: proposal, counter proposal, RFP, LOI, scope of work, construction pricing, space plan.
- Touring: toured, retour, tour feedback, decision makers.
- Dead: the reason in one line, such as "Tenant is in leases elsewhere."

**Numbers.** Dates as MM/DD/YY. A future date inside a line can be short ("on 8/26"), and a time reads "at 4:30". Square feet as "2,506 SF". Terms as "5YR" or "five year". Quarters as "1Q27" or "Q4".

**Abbreviations that are fine:** TREP, RFP, LOI, CA, FEX, SF, TT (tenant), LL (rare), MTM, VM, OWS, 1WS, 1CW, 2CW, 3CW.

**Avoid:** bare "T" for tenant, "Waiting feedback", run-on lines that mix updates, missing periods, typos and wrong years.

## 8. Leads on the report

Chris sorts his leads before he pulls, using the separate lead check. So a pull lists no lead follow-ups and proposes no lead stage changes. It shows each lead in its live HubSpot stage.

- **Stages shown:** New, Initial Info Sent, Following Up - Responsive, Following Up - Nonresponsive. Idle and Qualified are kept as hidden rows. Disqualified and "Christa to Delete" leads are left out. Chris removes duplicate lead cards himself, so read the card that remains.
- **Read stages live** at build time and again just before hand-back, never from a saved copy.
- **Lead name:** the business name when known. Otherwise "Undisclosed {type of business}", such as "Undisclosed Law Firm". If neither is known, "Undisclosed". Never a contact name, a brokerage, "TBD" or anything in brackets.
- **HubSpot first.** For a lead's size and contact, check HubSpot before email: the lead card, then the contact and company linked to it. HubSpot keeps a lead's email history on the linked contact, not on the lead card, so read it there. Go to the mailbox only for what HubSpot doesn't have.
- **Contact:** the broker and brokerage when a broker reached out, or the tenant's contact and company when the tenant did. Never "TBD" when an email signature or HubSpot has the firm.
- **Size range:** from HubSpot when it has one. If blank, take it from the lead's emails and propose it. "TBD" only when no email states a size, and then flag it. When email is needed, find a lead's emails by the contact's email address and name, never by property words. "No thread found" is never a reason to skip a lead.
- **Source:** if blank, "Broker" when a tenant rep clearly brought it. Otherwise "TBD", and flag it.
- An existing tenant is not a lead. A lead that already has a deal is not a new deal.

## 9. The pull, start to finish

1. **Quick check.** Before any long read, confirm HubSpot, Chris's mailbox, LibreOffice and the Excel library all work. If one fails, stop and say which.
2. **Read the rules** for the building's type and the comment style guide, every run.
3. **Read the last state.** `pulls/cache.json` holds what the last report showed. If there's none, read the latest past report so contacts and frozen rows match what the owner last saw. If the building has no template on file, stop and tell Chris. Today's baseline is Chris's finals from 11/24 (Westchester 11/25).
4. **Pull HubSpot.** Deals from the leasing pipeline by the building's project name, and leads by the building's assignment, keeping only exact matches to the building's names.
5. **Read email** for every active deal since its newest comment. Accuracy comes before saving credits, so every active deal gets a full read. Helpers that read email never write anything. If a read fails twice for the same deals, don't try a third time: mark them "couldn't read email" in the hand-back and carry on. Save progress as you go so a cut-off run resumes, but always re-read lead stages live.
6. **Write the lines and proposals**, each with its proof.
7. **Build** the Excel from the template, then the PDF. Look at page 1 and compare it with the sample printout. Save both in the building's `pulls/` folder under the building's own file name, adding " (2)" if the name is taken.
8. **Check.** Run `tools/check_report.py`, fix every error and look at every warning. Then walk the rules a script can't judge, and say in the summary that the self-check passed or list the exceptions.
9. **Independent review.** After the check passes, one fresh reviewer that didn't write the draft checks every new line and every proposed change against its email and answers ok, fix or unsure. Apply a fix only if the reviewer's email supports it. Otherwise keep the original and mark it a judgment call with both readings. Unsure also becomes a judgment call. Put the counts in the summary. The reviewer never writes files or HubSpot.
10. **Hand back** the Excel and PDF, a one-line summary of what changed since the last report, anything Chris must fix, the Action items, and a numbered list of proposed HubSpot changes. Each change gives its kind, target, from and to, why, and its proof. Clear ones come first, then judgment calls. Clear means the email says it plainly and the reviewer agreed. Chris can approve the clear group in one go.
11. **Apply** only the numbers Chris approves. A new comment goes on top of the deal's existing comments. Nothing is deleted, reworded or reordered, except an approved short replacement of one long line. Skip a line that's already there. Notes are never applied. Report each item as applied, failed or skipped. The Excel doesn't need rebuilding.
12. **Save the state** for the next pull, and refresh it after applying changes.
13. **Remind Chris** to re-check email the morning of the meeting. Much of what changes happens after the pull.

**After the meeting.** When Chris uploads his final, compare it with the draft, write down each difference a rule could have prevented, and propose rules for him to approve. His final becomes the next baseline. Any rule change is tested against the test set before it goes live.
