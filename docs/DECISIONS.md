# Decision record

| Decision | Status | Why and when to revisit |
| --- | --- | --- |
| Prepaid diesel in Lagos State, mobile PWA, independent sellers and existing trading relationships | Founder geography revision v0.16 | Apply local verification and release gates to every expansion |
| Prepaid to independent supplier, separate fee review, no live service | Founder baseline | Reassess with evidence under PRD §§46–48 |
| Next.js, TypeScript, Tailwind, shadcn/ui, FastAPI, PostGIS | PRD §15 proposal adopted for planning | Confirm compatibility in M0. Record any necessary changes |
| npm workspaces, Python venv, SQLAlchemy/Alembic, pytest and Playwright, local Compose | Suggested implementation | Optimise for a single repository and reproducible local tests |
| Integer litres in first diesel scenario, integer kobo and UTC | Demo default | Confirm merchant precision, rounding and tax disclosures before live design |
| Simulated OTP and second factor, local file store, local outbox, fixture-based AI | Demo default | Each real provider needs separate privacy, reliability and cost review |
| Timing and prices in scenarios | Hypotheses only | Replace with measured observations after approved research |

## Open business questions

Founder and counsel need service classification, supplier validation evidence requirements, consent and retention policy, fee treatment, customer terms and support responsibilities. Operations needs local coverage, emergency routes, hours, insurance acceptance criteria and escalation expectations. Finance needs pricing tests, tax handling and unit margins. Product needs buyer interviews on prepayment vs current credit, and a reason for buyers and sellers to return after a first match. None prevents simulated development.

For each change append date, owner, context, alternatives, decision, affected PRD IDs, tests, consequences and any updated release scope. Never store sensitive approval documents in Git.

## 14 December 2026 · Brand identity 1.0

The founder chose the refined Double L after reviewing it alongside Exchange. The project uses navy and lime, the paired strokes and the supplied outlined wordmark. Marketing and PWA work share the same identity. See [BRAND.md](../BRAND.md) and [DESIGN_PROMPTS.md](../DESIGN_PROMPTS.md). Logo selection is a visual decision. The delivery plan, original PRD requirements, trademark clearance status and live release scope remain unchanged. Run tools/verify_brand.py to check assets and colour pairings.


## 14 December 2026 · SITE packaging and motion

Codex implemented the founder's SITE brief using the existing static sources, Scroll Craft runtime and Python standard library. The preview serves an explicit public snapshot on loopback. Rebuilding replaces the output after validation. The offline export embeds both video sizes, fonts, images and licences. The player seeks within the clip in the same lens as the poster, preserving camera and route alignment across file and HTTP access. Reduced motion uses static images. The alternatives and art direction are recorded in [the design notes](../website/design/REFERENCE.md).

This decision covers SITE only. The website uses fictional examples. Build integrity, missing files and private routes are covered in tools/test_site.py. The next application milestone is M0.

## 14 December 2026 - M0 local foundation

Engineering owner: Codex. The first build adopts the proposed web and API stack for PRD sections 14-16 and RG01. The public site remains a separately served static snapshot. Next.js uses the local brand sources and a same-origin server route originally limited to health and readiness. The browser receives two status values and the simulation mode. No business provider or user route is registered. A 503 means the API answered but its database check failed. A 502 means the proxy could not verify the response. The browser labels the database unchecked in that case.

PostgreSQL holds synthetic records and an inactive illustrative polygon. The runtime role can read the migration revision but cannot read tenant records. Alembic and the seed use a separate owner, with explicit commands instead of startup mutations. Tests guard the dedicated database by name and marker. Use apps/api/tests/test_foundation.py, apps/web/tests and tools/check_stack.mjs to verify the separation. No release decision changed. Authentication and access policies are outside this milestone.

Compose pins PostGIS by digest and keeps the database in a named volume. The local Docker engine became unavailable during initialisation. The Windows fallback uses the same bootstrap SQL, credentials and migrations in a project-only PostgreSQL 17 cluster on a distinct loopback port. Both paths preserve stored data on shutdown. Keep the owner timeout separate from the short readiness budget so slow disk startup does not break migrations.

## 14 December 2026 · Lagos State launch strategy

The founder superseded the original single-neighbourhood plan. Phase 1 targets Lagos State, Nigeria. Phase 2 covers Abuja and Port Harcourt. Phase 3 covers other commercially viable Nigerian cities. Each market requires independent local validation. No phase grants permission to trade. Retain the historic site and hotel exercise. The app now reads a synthetic area catalogue and can calculate fictional comparisons on the server using POST /coverage without a business mutation. Market configuration, operational eligibility, sales permissions and approved territories remain separate decisions. See [coverage](COVERAGE.md) for GEO01–05, current limitations and the test matrix. Public site assets never include the application database or its configuration.

## 14 December 2026 · Project v1.3

Target Lagos State for diesel while checking eligibility per site. Keep Lekki as an example. Extend the aviation plan beyond reconciliation into reporting, private procurement, multi-airport accounts and partner finance. Introduce ZN01–04 and AV16–25. Group deferred finance AV06–07 under A3. No changes to live release permissions.

## 14 December 2026 · Project v1.4

The founder adopted the wider diesel and petrol recommendations. Keep seven service divisions with a shared assistant. Finance remains a partner option. Add DX01–08 to G1 and FX01–11 to F3, all deferred. Keep diesel first and F1 as the first proposed paid expansion. The interactive examples use fictional data and grant no live authority.

## 14 December 2026 · Project v1.4.1

The founder confirmed solar as a long-term expansion. Timing and product scope are undecided. This records strategic intent only. The seven divisions, 208 requirements, active milestones, website and release permissions remain unchanged.


## Version 1.4.1 integration

Retain the running M0 application, checked-in service configuration, the Double L and the reversible Lagos film. Preserve the earlier coverage history without counting it twice in the v0.17.1 baseline. GEO01 maps to PRD §1 and ZN01, GEO02 to ZN01 and ZN03, GEO03–04 to ZN02, and GEO05 to ZN04. The earlier checks cover only a local simulation. Keep identity, bidding, verification and administrative work in their assigned milestones. The website uses its own five-site examples. They are independent of the application’s 21 illustrative areas.

The M0 comparison follows ZN02 when verified zones overlap. Apply all other eligibility checks first. Withhold a supplier if the remaining rules disagree on delivery fees. Show a clarification message alongside any unaffected offers. Equal charges yield one entry with the earliest eligible estimate. The example does not contact a supplier or open a request.

## 15 December 2026 · Project v1.4.2

Use an unbranded tanker at a terminal, a city expressway and a jet intake for the marketing journey. These scenes remain useful as coverage expands. The interface labels define service availability. The proposed Lagos State pilot, supplier roles and later service plans are unchanged.

The integrated website preserves the local Scroll Craft runtime and Play journey controls. The first scene uses an opt-in scroll or playback timeline for the animated tanker, with the supplied WebP as its reduced-motion and network fallback. The fleet and aviation scenes use stills, camera movement and crossfades. Keep the existing bridge assets out of the public marketing build. The M0 application has its own unchanged artwork reference.

## M1 · Local access and supplier evidence

The earlier M0 restriction on tenant reads is superseded for the private workspace. The non-owner service can read the fields needed for server-side authorisation. Private site pins remain unavailable to that role. Membership changes increment the version, invalidate old challenges and sessions and require fresh sign-in. Only an existing organisation administrator may change a fictional staff assignment. Staff invitations are distinct from the M2 buyer–supplier relationships.

Use a synthetic number directory, challenge-bound inbox and separate operations challenge on loopback. The account directory cannot issue a session. Sign-in and logout have single-use or revocation semantics. Site, membership and credential changes use transactional version checks, command receipts and audit records. The service projects a private synthetic evidence record on request. No document is uploaded. Public coverage data remains independent of the private register. Capture original service geometry and prices as versioned simulation snapshots. No user action enables a live zone or creates a quote.

The seed records fictional founder and counsel examples with exact activity, territory and review scope. A local eligibility rehearsal cannot authorise real traffic. See [access rehearsal](M1.md).

## M2 · Consent, signatures and reconciliation

Give signing authority explicitly to four seeded representatives. Dispatch permission alone cannot approve an agreement. Keep the closed M1 roster and local outbox. The recipient can view the current invitation only in an authorised session. A buyer supplies site scope, including for supplier-initiated invitations. The database enforces a single outstanding connection per pair.

Record one agreement series per linked site. Both parties can propose revisions. Never update signed content in place. Recalculate eligibility, dispute status and effective dates when reading records and rehearsing terms. A pending amendment leaves a signed predecessor in force. A disconnected party can reconcile previously shared items and read original records. The preflight cannot grant live authority. Only fixture text from fixtures/m2 is accepted as a private attachment. See [M2 constraints](M2.md).

On this Windows host only the test database gets a longer connection budget during concurrent builds. The demonstration timeout is unchanged.

## 15 December 2026 · M3 private comparison

Use fixed fictional sites and recipient roles. Keep the existing public search separate from private, opt-in coverage. Maintain the clean M2 buyer and give the hotel its own seeded dual signatures. Use an exact plan and eligible-scope signature for review, immutable round and quote versions, and fresh checks before preview. Show monthly limits for clarification without dividing them into invented per-delivery budgets. Require prepaid terms and use one arrival instant within a same-day WAT window. Round only the displayed delivered unit rate to the nearest kobo. Compare exact integer totals.

A tied group uses on-time and in-full performance only when every member has at least ten resolved deliveries and a recorded rate. Otherwise use arrival, submission and stable ID for the whole tie. Use one eligible existing supplier as a benchmark only by explicit choice. No fee or compensation affects rank. An optional calendar download is local. The preview confers no authority for M4.

## 15 December 2026 · M4 approval and delivery

The local approval proof binds the member, request, recipient, exact quote and terms snapshot for up to two minutes. The five-minute supplier timer begins at award. Request locking, a unique round, a unique consumed proof, an active-booking constraint and command receipts protect retries. A new award preserves the previous ID. A buyer must review both the new audience and the changed amount. No fallback bypasses an exclusive site.

Separate site approval from team administration through explicit grants for seeded directors. Prefer the assigned recipient for the site. Fall back to an authorised household owner or site requester when no separate recipient exists. Show the identity before approval and require the same active member for receipt. Only dispatchers of the booked supplier can name a demo crew or report departure.

Represent payees with independent M1 bank verification references. Treat them as immutable and hide unverified instructions. No account-editing workflow or bank details. Use the supplier dispatch deadline as the simulated prepayment due time. Payment, delivery and discrepancy records remain separate. Buyer reports carry unique synthetic references. A contested or duplicate report never clears a payment. Cancellation after a report requires bilateral confirmation of external resolution.

In-app alerts are deduplicated and processed on local workspace activity. Missing receipt and payment confirmation reminders use 15 minutes for this demo. Store fictional ticket and evidence references only. Record actual rehearsal timestamps while allowing a future scheduled delivery to be rehearsed immediately. The first active operations reviewer receives a new discrepancy. The operations queue remains the fallback. M4 ends before a remedy, fee, refund or credit note.

## 2026-12-15 · M5 financial boundaries

The invoice month uses the issue date in Africa/Lagos. Balances and age buckets are current. Reports exclude unverified amounts from confirmed totals. Settled cost per litre divides net settled delivery bills, including delivery charges, by accepted litres. Imported records have no inferred volumes. An open complaint suspends settled reporting on that delivery. A paid shortfall can leave an overpayment requiring direct resolution by the parties.

An invoice report, supplier clearance and allocation are separate events. Keep the M4 prepayment path separate from historical receipts. Restrict splitting to the same buyer, site and supplier. Corrections append linked reversals. Require both parties to accept one proposal before operations posts an adjustment. Preserve canonical simulated evidence and a digest. Do not accept uploads or treat a reference as a real lab result.

Current awards have no approved disclosed rate. Keep these ledger entries at zero even after closure. Display hypothetical fee calculations separately. Subscription trials never renew. Use signed-in local notices on refresh and disable automated recovery, supplier credit applications and external messaging.
