# Diesel rules and transitions

PRD §§3–13 and 29 are normative. Anything described as a transaction is simulated in this build.

## Establish eligibility

1. Choose household or business context. Allow Lagos State location entry even outside mapped examples. Before a request, confirm site scope, independently authorised service zone, product AGO, recipient, access, litres, future arrival window and budget including delivery. Collect only missing fields.
2. Accepting an invitation establishes consent only. Invitations expire after seven days and resends invalidate previous links. Require both confirmations and eligibility checks. Neither debt nor supplier credit is accepted by linking. Private suppliers never appear in public discovery without opt-in.
3. Apply confirmed site, product, volume and date restrictions. Conflicting or unsupported terms → records only. A Net 30 agreement cannot become prepaid silently. A valid signed compatible amendment needs fresh confirmation. Never override exclusivity after a missed delivery.
4. Private mode uses the chosen seller. Marketplace uses buyer-reviewed eligible sellers. Hybrid includes both. Apply [ZN02](COVERAGE.md) per delivery point. Check credential status, access, geographic boundaries, radius, capacity, minimum order, agreement, product and payment method. Deduplicate overlapping suppliers. If applicable delivery fees disagree, withhold the affected comparison until the supplier clarifies its charge. Treat delivery fees, distance and supplier-provided ETA separately. For suggestions rank preference hits descending, unknowns ascending, then stable ID. Show three at a time with missing price and ETA marked Awaiting quote.
5. Pin the original relationship per pair at request time. Present recipients before inviting. The supplier sees an approximate area, access needs and its own bid. Release exact site and contact only to assigned authorised people after booking.

## Pricing and award

- Snapshot stock confirmation, quote revision, expiry, unit price, delivery, tax treatment, other fees and ETA. Total kobo = litres × price_kobo + delivery_kobo + additional_kobo. Count tax only once. Reject changed quantity, unclear fees, expired or withdrawn versions. Keep late or over-budget offers visible to the buyer as excluded with reasons.
- Sort eligible offers by delivered total, then on-time-in-full rate if the tied sellers each have at least ten resolved orders, then arrival, submission time and stable ID. For a multiway tie with insufficient history use timing across the group. No commission influence. Store rule version and explanation. Compare savings only against like-for-like current offers.
- Private offer can be accepted immediately. At 15 minutes flag a single open/hybrid offer or propose a revised window. Do not invent a second offer. Changing mode or material terms closes that round and invalidates prior approvals.
- Lock request, eligible offer, credential and permission records. Recheck scope, version, expiry, totals, terms and review proof. Save one pending booking. No automatic fallback. A seller has five minutes to confirm. Reject at the exact deadline or later. Expire and alert once.

| Transition | Actor | Preconditions and failure |
| --- | --- | --- |
| draft → open → awaiting approval | requester | Confirm audience, save eligible quotes. Declining leaves no booking |
| awaiting approval → awaiting supplier | approver | Authorise one exact quote. Contention yields latest state |
| awaiting supplier → booked | supplier dispatcher | Reconfirm stock, arrival and dispatch deadline in time. Otherwise expire |
| booked → in transit | supplier only | Confirmed prepayment and valid assignment, checks still pass. Buyer report alone is insufficient |
| in transit → awaiting receipt | assigned driver or supplier | Submit ticket, actual time and volume. Missing evidence triggers review |
| awaiting receipt → delivered or disputed | named recipient | Confirm accepted quantity or complaint. Silence stays pending |
| disputed → resolved | authorised case reviewer | Record evidence and mutually acknowledged remedy. Allow reopening. Never alter original records |

A buyer can withdraw an unbooked request. After booking, require documented supplier cancellation and payment resolution before any substitution. Only a supplier redirects vehicles. New eligible offer plus fresh buyer approval is mandatory. Where permissions expire, preserve history and permitted support while stopping affected actions.

## Financial invariants

- Buyer reports transfer → supplier finance confirms cleared receipt → allocation. Corrections are new linked entries. Distinguish unallocated cash, overpayment and refund owed. Never assume a screenshot, AI response or delivery confirms payment.
- Outstanding = original amount − applied credits − confirmed allocations, accounting for reversals. Positive overpayment becomes a separate credit/refund record. Collectible = max(0, outstanding − disputed portion). Never remind on contested sums, records-only contracts or closed accounts. Implement F03 ageing and F04 schedule once per authorised recipient.
- All supplier participation and basic buying are free at launch. Never post, accrue or simulate a supplier liability, even for a new introduction, dispute closure, repeat order or historic approval. Preserve freight, tax, private terms and direct supplier settlement. Only buyer organisations can choose Business, Enterprise or contracted Enterprise Plus software. Keep onboarding, training and integrations separate. No live billing, public price, paid ranking or guaranteed savings.

## Project 1.7 · Scope and controls

An invitation requires identity, consent and verification before access. Private outside records → explicit sharing → counterparty decision → linked correction → renewed statement approval. Keep approval, evidence, payment and close distinct. A study observation can be consented, withdrawn or expired. It never becomes a bid or order. See [enterprise](ENTERPRISE.md) and [Abuja](ABUJA.md).

## Deferred gas workflows

Follow [Gas buyers and suppliers](GAS_MARKETPLACE.md). Buyers and suppliers may start a private invitation. Each confirms independently. Buyers alone may request alternatives. For a new supplier, review the approved location, capacity, product, service area and expiry before each scoped offer. The proposed service records independent delivery evidence and direct settlement. A cross-site stock suggestion, research consent or draft enquiry cannot initiate a purchase.

## Gas illustration

Start private. For Marketplace or Hybrid, require the buyer's explicit choice, a clear agreement and permission to approach alternatives. Compare eligible terms only. The supplier example shows a single opportunity after opt-in and a passing fictional review. For a delivery discrepancy hold the disputed amount, review the evidence and show any agreed credit once. All flows end inside the preview.
