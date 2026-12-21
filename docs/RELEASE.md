# Security and activation policy

Simulation is the sole runtime in this kit. This document defines internal project controls. It does not establish the company's legal classification. Treat the dated legal research and draft enquiry in PRD §§46–48 as input for Nigerian counsel. No determination, licence, partner agreement or submission is represented as complete.

## Enforcement

Lagos State is the addressable launch market. Neither a launch phase nor enabling a demo area authorises live activity. Check the applicable territorial decision and current supplier evidence for each site, product and customer type. A partial approval never propagates to overlapping or adjacent zones.

- Default deny. Configuration must reject non-simulation or unrecognised modes. Demo decisions affect synthetic transactions only. Refuse real destinations and production credentials. Use a local message sink, local model stub and isolated private file volume. No outgoing webhooks, payments, invites, external AI calls or background sync.
- Future live work needs a separately reviewed implementation and deployment with distinct infrastructure, keys, databases, queues, documents and telemetry. Never promote seeded identities, test approvals, private files or simulated balances.
- For every activity record the entity, product, customer class, territory, operation, fee basis, evidence, issuer, effective limits, review/expiry, counsel review and founder decision. Resolve narrowly. Missing, disputed, ambiguous, stale, expired, revoked, suspended, changed or pending scope denies the affected action. File an incident on mismatches. Recheck on every request and job execution.
- Reporting, subscriptions, discovery, invitations, bidding, ordering, proof, buyer implementation, card controls and finance have separate scopes. No free-trial exception. Both supplier eligibility and platform policy must pass. Preserve only permitted support, correction and records access when a permission lapses. No automatic cancellation or replay. A restoration needs fresh recorded review.
- PRD §48 asks NMDPRA about service permits (MDOGISP), marketing, matching, orders, buyer software and exchange classification. Keep securities-style exchange and transaction clearing outside scope. Obtain any applicable approvals before activating the corresponding service. Reassess each product and airport, including aviation authority requirements, and each partner-led finance or card service. A regulator enquiry alone is insufficient.

## Authority matrix

| Actor | Allowed within scope | Always deny |
| --- | --- | --- |
| Household owner | Own site request, approval and delivery response | Other households, supplier records |
| Buyer admin | Manage sites, grants and connections | Granting authority in another company |
| Requester | Create draft, request authorised quotes | Approval without separate grant |
| Approver | Compare, accept current offer, cancel under rules | Supplier confirmation or editing quotes |
| Recipient | Confirm assigned litres or report issue | Editing contract or payment terms |
| Supplier admin / dispatcher | Bid, confirm stock, manage own jobs | Competing quotes or buyer internal budgets |
| Assigned driver | Own assigned job and delivery proof | Prices, ledger, unrelated jobs |
| Supplier finance | Record and allocate receipts, reconcile own accounts | Binding buyer acceptance or credit under pilot |
| Buyer finance | Review bills, report transfers, export scoped reports | Declaring seller receipt |
| Operations reviewer | Credential and assigned case review with audit | Acting for a buyer or seller, granting credit or dispatching |
| Assistant | Scoped retrieval and draft preparation | Binding actions, permission escalation or money movement |

## Required controls

Use bounded sign-in attempts, short-lived single-use hashed challenges, session rotation, operations second factor, idle and absolute expiry, revocation on removal and generic sign-in errors. Use secure HttpOnly SameSite cookies and CSRF protections. Require secure transport for non-loopback environments. Restrict origins, response fields and request sizes. Minimise data returned before booking. Require approval for sensitive exports. Protect file downloads with scoped checks and short lifetimes. Restrict file types and sizes, inspect actual content, randomise names and quarantine until validated. Never execute macros. Protect CSV exports against spreadsheet formulas. Audit access to sensitive records without retaining secrets or raw prompts.

Maintain a data inventory covering identities, locations, contracts, invoices, messages and evidence. Assign purpose, access, retention, deletion and appeal handling with counsel before any real data. Do not impose unreviewed retention durations. Never infer wrongdoing from photos, telemetry gaps or a risk score. Escalate urgent safety concerns to verified emergency channels without waiting for chat.

## Project 1.7 · Scope and controls

Separate decisions for bulk data, reporting subscriptions, site eligibility, aggregation, external disclosure, supplier introductions and transaction fees. Do not infer permissions from infrastructure, a participant or the diesel pilot. Deny live actions, provider exports and geographic expansion by default. Independent operators retain responsibility for sale, delivery and invoicing.

All supplier participation and basic buying are free at launch. Never post, accrue or simulate a supplier liability, even for a new introduction, dispute closure, repeat order or historic approval. Preserve freight, tax, private terms and direct supplier settlement. Only buyer organisations can choose Business, Enterprise or contracted Enterprise Plus software. Keep onboarding, training and integrations separate. No live billing, public price, paid ranking or guaranteed savings.
