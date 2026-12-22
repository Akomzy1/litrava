# Service catalogue · v2.0

**LitravaEnergies is an AI-powered energy procurement, management and intelligence platform in development.** The website illustrates four chapters. The nine proposed divisions share a single brand and one assistant.

| Division | Customer decision | Value to test | Proposed route to revenue |
| --- | --- | --- | --- |
| Market | Who can supply this site on time at the best total cost? | Fewer unsuitable bids and clear delivery fees | Free basic buying and all supplier activity |
| Contracts | Can we work with the supplier we already know? | Preserve negotiated terms, see changes, monitor renewal dates and manage receivables | Advanced contract and portfolio subscriptions |
| Gas | Who can supply my sites, and how do I manage customers or branches? | [Private and new LPG partners](GAS_MARKETPLACE.md), stock, billing and research | Optional buyer reporting only, subject to approval |
| Audit | Can both sides reproduce a balance? | Four-way match, corrections and controlled close | Free core and optional enterprise controls |
| Fleet | What did each vehicle buy and what needs review? | Replace paper records, match cards and mileage, investigate discrepancies | Per-active-vehicle subscription |
| Aviation | What was agreed, uplifted, billed and credited? | Trace each fuel cost to a flight, ticket and agreement | Operator reporting and later multi-airport subscriptions |
| Verify | Did the buyer receive the quantity recorded? | Resolve shortfalls and quality complaints with independent evidence | Optional verification and evidence services with disclosed terms |
| Pay | Who owes what and which adjustments have cleared? | Reconcile direct payments, balances, approved vouchers and future bank-issued cards | Optional buyer finance controls. No payments or partner income at launch |
| Insights | When should we reorder, and which costs need review? | Compare sites, generator efficiency, fleet spend and documented anomalies | Premium analytics and paid enterprise integrations |

**Ask LitravaEnergies** can explain authorised data and prepare a draft for review. The same access rules apply to forms, reports and chat. Keep financial partner options separate from the basic product. The supplier receives payment directly. New and existing suppliers participate free.

## Sequence

1. **Lagos State diesel** — Develop the M0–M9 simulated buying journey. Check eligibility for every site. Trial optional monitoring and purchasing controls separately under G1.
2. **Gas** — Lagos bulk LPG after diesel. Separate [Abuja research](ABUJA.md) can run alongside planning. No provider-facing data release.
3. **Petrol for customer fleets** — Validate an existing-card reporting trial first. Evaluate station services, partner products and advanced analytics separately. Fleet software does not grant permission to issue cards.
4. **Aviation** — A one-airport reconciliation study may run in parallel if authorised. Private procurement and partner finance require distinct decisions.

Buyer software prices are private hypotheses. Test willingness to pay, support time and delivery cost. Do not count a questioned charge as savings, a fuel payment as platform revenue or a second import as a second purchase. Keep third-party costs, recurring revenue and one-time integration fees separate. No right to operate, finance or bill is conveyed by these documents.

## Where to build

- [Diesel services and generator examples](DIESEL.md)
- [Fleet controls and petrol examples](FLEET.md)
- [Jet A-1 service plan](AVIATION.md)
- [Private accounts and audit](ENTERPRISE.md) and [gas studies](GAS.md)
- [Geographic coverage](COVERAGE.md)
- [Expansion tests](EXPANSION.md) and [release boundaries](RELEASE.md)
- [Design briefs](../DESIGN_PROMPTS.md) and [implementation prompts](../BUILD_PROMPTS.md)

### Service navigation in v1.9.2

The [service catalogue](../website/services.js) supplies the desktop dropdowns and mobile disclosures. Commercial services remain disabled.

| Group | Coming Soon | Interactive previews or calculator |
| --- | --- | --- |
| Diesel | Find a Diesel Supplier, Place a Diesel Order, Track a Delivery, Request a Quality Check | Compare Diesel Quotes, Check a Delivery, Estimate Generator Costs |
| Gas | Find a Gas Supplier, Become a Gas Supplier, Manage My Gas Business | Compare Energy Costs (calculator) |
| Fleet | Manage My Fleet, Connect Existing Fuel Cards, Monitor Fuel Use Live, LitravaEnergies Fuel Cards | Review Fleet Mileage, Investigate a Card Charge, Compare Petrol Stations |
| Aviation | Find a Jet A-1 Supplier, Request Private Quotes, Track Flight Costs, Manage Multiple Airports | Reconcile a Jet A-1 Invoice, Compare Jet A-1 Offers |
| Enterprise | Audit & Financial Controls, Fuel Consumption Monitoring, Fraud Detection, AI & Business Intelligence, Integrations, Book a Demo | Enterprise Overview, Procurement Management, Invoice Reconciliation, Estimate Your Savings |
| For suppliers | Become a Supplier, Invite My Buyers, Submit Private Quotes, Track Receivables | Supplier Guide, Preview a Buyer Invitation |

When a local example is ready, add the tested dialog in `website/demo.js`, move its catalogue label from `upcoming` to a `[label, dialogId]` entry in `previews` and update both menu tests. Gas reuses the role labels from `GasRoles.paths`. Keep the public availability decision in `services.js`. A new preview never grants trading permission.

### Gas availability

Find a Gas Supplier, Become a Gas Supplier and Manage My Gas Business are Coming Soon. Compare Energy Costs is available as an illustrative tool. Explore Gas shows proposed services separately. Independent providers remain responsible for physical supply, transport, delivery and invoicing. Buyers contract and settle directly.
