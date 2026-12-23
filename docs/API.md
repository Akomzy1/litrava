# API handoff

Prefix /api/v1. These are planned interfaces. Publish FastAPI-generated OpenAPI in M0 and refresh with every route change. Generate TypeScript request and response types from the checked-in specification. Fail CI on drift. Use strict inputs and explicit response allowlists. Browser receives a secure same-origin session cookie, never a bearer token in local storage. Require CSRF proof for browser changes. Public health responses contain no configuration details.

## Route inventory

| Phase | Method and relative path | Input → output |
| --- | --- | --- |
| M0 | GET /health, GET /ready | process → {status,mode} and database readiness, 503 on unavailable DB |
| Geography | GET /coverage | enabled markets and their illustrative locations, no private addresses |
| Geography | POST /coverage | one example zone or test longitude and latitude, market, litres, payment, time limit and usual-only preference → simulated options or an explicit empty reason. `fee_review_required` flags sellers withheld due to conflicting charges, including alongside valid comparisons. No mutation. Invalid criteria return 422 and storage failure returns 503 |
| M1 | POST /auth/challenges, POST /auth/verify, POST /logout, GET /me | synthetic contact → challenge, proof → session with available site grants, revoke, get current view |
| M1 | GET /sites, GET /suppliers/{id}, POST /credentials/{id}/reviews | permitted views, reviewer decision plus evidence → status |
| M2 | POST /invitations, POST /invitations/{id}/respond, POST /links/{id}/disconnect | direction and recipient, single-use proof and response → scoped link status |
| M2 | POST /agreements, POST /agreements/{id}/versions, POST /agreements/{id}/acceptances | scoped terms, revision, signer confirmation → version and eligibility |
| M3 | POST /shortlists, POST /requests, POST /requests/{id}/rounds | plan → reasons, confirmed site and quantity → draft, mode and explicit recipient IDs → open round |
| M3 | POST /rounds/{id}/quotes, GET /requests/{id}/comparison | seller offer → immutable version, buyer → ranked eligible and labelled excluded offers |
| M4 | POST /requests/{id}/awards, POST /bookings/{id}/confirm, POST /bookings/{id}/cancel | reviewed quote, confirmation or reason → current state |
| M4 | POST /bookings/{id}/assignments, POST /bookings/{id}/milestones, POST /deliveries/{id}/responses | supplier assignment, authorised update, recipient volume and evidence → event and status |
| M4–M5 | POST /files, GET /files/{id}, POST /cases, POST /cases/{id}/events | bounded upload → quarantine ID, scoped retrieval, complaint and approved summary → case history |
| M4–M5 | POST /invoices, POST /payment-reports, POST /receipts, POST /allocations, POST /credit-notes | documents and amounts → reference and recalculated balances. No movement of money |
| M5 | GET /reports/sites, GET /reports/ageing, POST /exports | site and period → redacted report or scoped expiring export |
| M6 | POST /threads, POST /threads/{id}/messages, GET /threads/{id}, POST /handoffs | text and selected context → answer, citations or draft. Explicitly confirmed summary → ticket |
| M1–M8 | GET /commands/{key}, GET /operations/queue, GET /events (WebSocket upgrade) | session-scoped lookup, staff queue, minimal refresh events. Command lookup in M1, WebSocket in M7 and queue in M8 |
| M8 | GET /policy/decisions, POST /policy/simulations | authorised audit review and isolated policy evaluation. No production activation route |

## M1 implementation

The browser calls the allowed paths through /api/v1/access/ on the web origin. FastAPI uses /api/v1/ directly. All access endpoints require X-Litrava set to workspace. The local cookie binds GET /auth/inbox to a single current challenge. POST /auth/verify returns the next stage. Operations requires a second proof. Session cookies never appear in JSON.

Use GET /me for the scoped workspace and GET /sites for assigned sites. POST /sites/{site_id}/select takes an empty object. POST /members/{member_id}/access assigns a fictional colleague to sites or removes them. GET /suppliers/{supplier_id} shows allowed fields. GET /credentials/{credential_id}/evidence checks document scope. POST /credentials/{credential_id}/reviews appends a review. GET /suppliers/{supplier_id}/eligibility/{zone_id} checks dispatcher credentials only. GET /policy/records is a read-only operations view of simulation decisions. See [M1](M1.md) and the [generated API](../contracts/openapi.json).

## M2 implementation

Use the same protected browser proxy and session as M1. GET /relationships returns only the representative's permitted links, private invitation proofs, decisions, documents, service area labels and historical items. The outbox is local. The bearer proof alone cannot replace an authorised session. The API accepts POST commands as follows.

| Path | Purpose |
| --- | --- |
| /invitations | Confirm a prior trading relationship and issue a scoped invitation |
| /invitations/{id}/respond, /resend or /revoke | Respond once with the recipient proof or manage it as sender |
| /links/{id}/recheck or /disconnect | Recheck prior consent and current eligibility or stop new activity |
| /agreements/{link_id}/versions | Create the first document or a new proposal for a linked site |
| /agreements/{document_id}/acceptances or /hold | Sign an exact fingerprint or pause a contested version |
| /links/{id}/check-terms | Read-only prepaid clause rehearsal. No order, bid or charge. |
| /links/{id}/export | Revalidate private access and current revision for a history download |
| /history, /links/{id}/share, /history/{item_id}/respond | Save privately, share selected records or confirm or dispute an individual item |

For a new invitation or private invoice use If-Match 0. A historical response uses the item version. All other changes use the relationship version. The versioned history export records access but never changes the agreement. The clause rehearsal uses neither mutation header. Dates are WAT calendar dates. References and evidence are fictional. See [M2](M2.md).

## Mutation protocol

Every business mutation takes Idempotency-Key (unique client UUID), and existing aggregates require If-Match with the expected version. Return 201 for creation, 200 for updates and original result for identical replay after access checks. Same key with changed payload yields 409. Store command and domain result atomically. Lock or serialize concurrent attempts. A retry after revocation never exposes the previous response. If an outcome is uncertain query /commands/{key} before retrying. Never send a new key for the same intent.

Example award body (aliases stand for seeded UUIDs). The server derives actor, seller, site and final amount from its current records.

```json
{"quote_id":"offer-B","quote_version":1,"terms_version":1,"reviewed_total_kobo":76600000,"review_token":"single-use-demo-reference"}
```

Bind the short-lived review token to the actor, organisation, action, request revision, quote, terms and amount. Consume once in the award transaction. Replay lookup precedes token expiry checks for identical completed commands. Require renewed review on any substantive edit.

Error body example: `{"code":"QUOTE_EXPIRED","message":"Request a fresh price.","request_id":"demo-correlation","retryable":false}`. Use 401 unauthenticated, 403 disallowed action, 404 unknown or inaccessible record, 409 invalid transition, 412 stale revision, 422 field error, 429 throttled and 503 unavailable. No private identifiers or stack traces. Lists use scoped opaque cursors, stable identifier tie-break and bounded page size. Validate file and export access on download as well as creation.

## M3 implementation

Use the private /api/v1 routes via the workspace proxy. GET /procurement projects the active buyer site's drafts and comparisons or a dispatcher's own invitations and latest offers. POST /preferences takes a connected supplier or null and the site preference version. Draft creation uses If-Match 0. POST /shortlists has no side effects and returns a signed review of the plan and current options. POST /requests/{id}/rounds requires the plan, review, chosen recipient IDs, confirmation and current request version. Retrying or POST /requests/{id}/cancel invalidates the earlier round. Use the invitation version for quotes and POST /rounds/{id}/decline. Mutations use the normal command key and version rules. 

GET /requests/{id}/comparison recalculates on the server. POST /requests/{id}/preview checks the request version, offer ID and revision again and logs access. M4 returns a short-lived proof only for an authorised approver. A separate confirmed award is required. See contracts/openapi.json and [the rehearsal](M3.md).

## M4 delivery API

Private routes remain under /api/v1. Review tokens expire in two minutes or at quote expiry. Send the current request version, token, offer ID, revision, integer total, explicit replacement flag and confirmation to POST /requests/{identifier}/awards. The request version changes on award. Replay the same command key after a lost response. Reopening a failed request requires explicit replacement consent in POST /requests/{identifier}/rounds. The original offers cannot re-enter the new round.

GET /bookings returns the current site or supplier projection with permitted actions, up to 50 recent records. GET /booking-alerts shows limited support notices after reviewer sign-in. Each booking command requires the current booking version and an independent command key. Server checks apply even when a stale screen offers a button.

| POST path | Scope |
| --- | --- |
| /bookings/{identifier}/confirm | Winning dispatcher confirms stock and dispatch deadline |
| /bookings/{identifier}/cancel | Buyer withdrawal before confirmation or documented supplier cancellation before departure |
| /bookings/{identifier}/payment-reports | Approver reports exact prepayment to the reviewed fictional payee |
| /bookings/{identifier}/receipts | Finance confirms or contests, or finance and buyer separately acknowledge a cancelled payment resolution |
| /bookings/{identifier}/assignments | Supplier selects its own fictional crew |
| /bookings/{identifier}/milestones | Departure, revised estimate or meter ticket from that supplier |
| /deliveries/{identifier}/responses | Named recipient records volume and evidence using the booking identifier |

Use contracts/openapi.json for the exact fields. This scope never executes a transfer, refund, fee or vehicle instruction.

## M5 · Reconciliation

Use the authenticated workspace gateway and current access scope. All values are simulated. Money is integer kobo and dates use the Lagos calendar. The same command and version headers apply. New records start with If-Match 0. Confirming a receipt uses its transfer version. Allocation uses the target invoice version and locks both records.

| Route under /api/v1 | Purpose |
| --- | --- |
| GET /finance/{month} | YYYY-MM statement, current ageing, local notices, permitted actions and role-specific monthly summary |
| GET /files/{identifier} | Check invoice scope and digest before returning the synthetic record |
| POST /invoices | Supplier finance enters one original for a connected customer site |
| POST /payment-reports, /receipts, /allocations | Buyer report, supplier finance clearance and application or linked reversal proposal. The buyer must independently accept before posting. |
| POST /cases/{identifier}/events | Verify, dispute, submit evidence, escalate, record independent findings, propose, respond or close |
| POST /refills | Set or stop an in-app site reminder |
| POST /subscriptions, POST /subscriptions/downgrade, POST /subscriptions/enable, GET /reports/fee-trial | Buyer admin only for trial changes, enabled users and sites. Legacy finance read always returns zero. No client amounts. |
| GET /origin-reviews, POST /origin-reviews/{identifier} | MFA reviewer queue and one evidence-backed decision per disputed introduction |
| POST /exports | Confirmed, audited redacted CSV for one authorised site and invoice month |

The API contract defines each request. Operations can see case records and an aggregate scorecard. That role cannot export invoices or receive customer receipts. See [M5](M5.md).

## M6 · Ask and Help

Authenticated local routes under /api/v1. Use If-Match and Idempotency-Key as for other workspace commands. Generate a UUID for a new conversation with version 0. The authorisation scope comes from the session.

| Method and path | Result |
| --- | --- |
| GET /ask | Recent conversation summaries, permitted record labels and support cases |
| GET /ask/{identifier} | Freshly authorised answers and citations for the current member and site |
| POST /ask/{identifier}/messages | Save a normalised intent, without commercial side effects |
| POST /ask/{identifier}/support | Confirm a separate editable support preview with current snapshot and selected evidence |
| POST /help/{identifier}/events | Confirm a scoped staff update, requester follow-up, resolution or reopening |

On an interrupted command, use GET /commands/{key} then refresh the inbox. The assistant never submits an order. Existing procurement, billing and fulfilment commands remain separate.

## Project 1.7 · Scope and controls

Proposed authenticated routes include POST /links/{id}/site-proposals, POST /record-imports, GET /reconciliations/{id}, POST /statements/{id}/decisions and POST /periods/{id}/reopen-requests. Enforce tenant scope, versions and idempotency. Research stays outside marketplace routes. A future isolated comparison accepts permitted fields only, omits hidden rows and denies anonymous or provider queries. Reject incompatible units and expired scope. No public demand endpoint.

## Diesel controls through M6

The following paths use the existing /api/v1 prefix and local session. See [the rehearsal](DIESEL_CONTROLS.md).

- POST /requests/{identifier}/opening checks an independent site approver, latest round, reply deadline, conflict declaration and any limited-competition exception. The comparison contains no offered, declining or waiting suppliers while sealed.
- GET /reconciliation groups invoices by site and supplier. Buyers see the active granted site. Supplier finance sees its own accounts. A recipient gets an independent receiving form without amounts.
- POST /reconciliation/events checks the current digest, If-Match and Idempotency-Key. The service restricts evidence, decisions and adjustment actions by role. Reusing an evidence reference cannot post a second quantity or adjustment.
- POST /reconciliation/export revalidates the financial grant and digest, records access and returns the exact statement string, its SHA-256 and the decision history. The pack excludes budgets, prior supplier totals and recipient contact data.

The OpenAPI contract and web types are generated with `npm.cmd run schema`. All amounts use integer kobo. Volume is recorded in whole litres.

### Diesel review additions · migration 0013

Site lists add `location_id` and `location` for grouping. The selected `site_id` is still the exact grant partition for one asset and cost centre. Never substitute the parent location ID for a scope. Approval, historical exports, timers and assistant threads all retain their own scope.

Delivery responses accept optional `final` (default true) and `rejected_l` (default 0). Non-final responses require a clean count, a distinct proof and a positive remainder. Submit a fresh supplier ticket before the next count. Job projections include receipts in `drops`. Partial totals remain separate from final figures and settlement. Previous single-receipt rows preserve their existing evidence.

An allocation with `reverses` now **proposes** a correction. The response acknowledges the proposal only. The buyer reviews the current statement digest and sends `approve` or `decline` with the exact proposal target to `/reconciliation/events`. A negative posting can only follow approval. Cash stays unchanged on proposal or decline.

For compatibility, the monthly form uses the current reporting month and the active term revision. A reporting month never grants access. Origin decisions require the referral version, outcome, corresponding reason, fictional proof and explicit confirmation. Both use the existing command key and audit path. Decisions preserve the original trial or introduction. No charges or outbound operations.

`GET /reports/buyer/{version}/{feature}` rechecks membership, site, scoped finance access and current buyer plan before reading the site's current case totals. It is a local entitlement exercise. Retired fee fields always project zero or false. Browser writes include X-Workspace-Scope for stale-tab protection. Never log or persist the session-bound draft key from /me.

## M8 simulation

GET /operations returns a market-scoped desk with a default 30-day period. The API also accepts days=7 or days=90. GET /operations/audit verifies the zone histories before returning signed events. POST /operations/zones/{identifier} uses If-Match and Idempotency-Key. Supply an action, fictional evidence reference, reason and confirmation. Creation also requires a unique name and [west, south, east, north] inside the referenced area. Newly created areas have their own revision sequence. See [review roles](M8.md).

POST /operations/tickets/{identifier} is restricted to full operations reviewers with MFA and assigned markets. Use the current history length as the revision with If-Match, an Idempotency-Key, a permitted step, a fictional DEMO- proof reference and confirmed=true. The steps are claim, escalate, close, reopen and a single retry for a simulated notification. Retry has no external effect. Queue counts reflect source records. Case history and the pilot scorecard are withheld from area-only reviewers. Export checks the command journal before returning role-scoped records.

## Enterprise 2.1 · local software contract

- GET /subscriptions resolves current buyer access, usage, exact dates, reminders and scoped retained results. Staff cannot view billing history. The buyer administrator is the simulated billing contact. Supplier and operations roles have no software desk.
- POST /subscriptions/simulate uses the current organisation event version, a session-scoped command key and explicit confirmation. Admin commands simulate a dated trial, an agreed Plus pilot, a 30-day paid example, a pending transfer, confirmed settlement or cancellation. Transfer evidence alone creates no rights. No gateway callback is exposed. Request records an employee request locally.
- Report and schedule commands require the current term version and authorised site. Release checks the stored site, actor and original grant revision again. GET /subscriptions/reports/{identifier} can return only an existing permitted snapshot. A historical download never runs fresh analysis.
- GET /reports/buyer/{version}/{feature} checks access before and after computing results. The ordinary statement, essential supplier reconciliation, basic CSV and open disputes retain their own financial rules. Ask reconstructs advanced answers from live permissions on each read. No live integrations.

### ENT1 · Local monthly close

Use YYYY-MM for the month and the authenticated buyer site. GET `enterprise/{month}` reads the current version or a retained signed snapshot. POST `enterprise/{month}/preview` validates a private batch and returns a digest. POST `enterprise/{month}` requires If-Match, an idempotency key, confirmation and an active term version. Decision digests bind reviewers to the statement they saw. GET `enterprise/{month}/evidence` returns signed historical versions without creating a new analysis. See the [rehearsal](ENT1.md).

### ENT1 · Portfolio endpoints

All paths below are relative to the authenticated simulation API. The web proxy sends private, uncached responses. Existing decision headers and active term checks apply.

| Path | Behaviour |
| --- | --- |
| GET `portfolio/summary/{month}` | Read signed subtotals in kobo for authorised sites. Net is nullable. |
| POST `portfolio/workbook` | Validate base64 XLSX with month and term. Review returned data and digest before the normal close import. Only this request allows 180,000 bytes. |
| GET or POST `portfolio/invitations` | Director reviews examples and last batch or confirms the selected one-based row numbers with the reviewed digest, term and batch version. |
| POST `portfolio/invitations/preview` | Screen 1–200 directory codes. Both invitation writes are limited to 16 KiB including JSON. |
| GET or POST `portfolio/grants/{month}` | Director reviews grants or confirms one member, document, hours, revision and term against the desk version. |
| POST `portfolio/grants/{id}/revoke` | Confirm revocation with expected version zero. No renewal required. |
| GET `portfolio/room` or `portfolio/room/{id}` | Read current personal grants or one allowlisted invoice projection. Every read checks the current site, viewer, signed revision and expiry. |

Previews do not create business records. Commands use If-Match and Idempotency-Key. Other request bodies keep the 2,048-byte limit.

### ENT1 · Allocations and commercial reports

- GET `allocations/{month}` lists eligible open sites for the current authorised preparer. POST `allocations/{month}/preview` checks receipt quantities, aggregate source identities, budgets and integer cost shares. The digest binds the selected sites, current site seals, subscription version, source data and calculated shares.
- POST `allocations/{month}` requires the same draft, digest, confirmation, Idempotency-Key and the preview version as If-Match. A single database transaction appends one sealed revision per site and reserves the common document keys once. Site approvals remain separate.
- POST `operations/commercial` accepts optional business, enterprise and enterprise_plus rates in integer kobo. The full MFA reviewer receives aggregate simulated activity only. No request can change prices or recognise revenue.

### ENT2 · Operating evidence

GET `usage/{month}` returns the current buyer site's authorised measurements, calculations, review actions, paired-transfer destinations, version and exclusive term end. GET `usage/{month}/board` requires board rights and compares the selected and previous month across enabled finance grants. POST `usage/{month}` accepts one confirmed plant, transfer, card or review entry with term version, If-Match and Idempotency-Key. Each source has a unique reference and owner. The existing JSON body limit remains unchanged. See [ENT2](ENT2.md).
