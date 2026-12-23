# Decision record

| Decision | Status | Why and when to revisit |
| --- | --- | --- |
| Prepaid diesel in Lagos State, mobile PWA, independent sellers and existing trading relationships | Founder geography revision v0.16 | Apply local verification and release gates to every expansion |
| Prepaid to independent supplier, buyer-funded software, no live service | Founder baseline | Reassess with evidence under PRD §§46–48 |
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

Awards never create platform charges. Keep historical matching records read-only and buyer trials separate. No renewal, automated recovery, supplier credit application or external message.

## 16 December 2026 · M6 and the v1.7 documents

The supplied v1.7 archive adds EN04 to M6. Import that single requirement and the enterprise reference, retaining the working checkout and earlier test evidence. The Abuja prompts, 90-day plan and industry review keep Lagos prepaid diesel as the first pilot. Treat LPG as a future study and Abuja natural gas, CNG and power as separate research. No study inputs, private contact data, pipeline claims or commercial estimates enter this application.

The assistant uses an allowlisted local interpreter and typed record projections. No model provider key or external call. Separate per-member, organisation, role revision and site threads store normalised intents. Recompute answers from currently permitted records and label the check time. Show changes in a new draft and require the standard form to recheck scope, totals and terms. Default missing preferences to an explicitly displayed draft window and market mode. Never silently substitute prepaid terms for credit.

Support is a separate reviewed local form. Queue delivery to the booked supplier, billing to supplier finance where appropriate and quality to the review desk for independent assessment. Deduplicate per conversation and linked record for this member. Give staff the approved summary, linked identifier and selected synthetic references only. The simulated 09:00–17:00 WAT weekday hours and update targets are rehearsal assumptions. No real staffing, notifications or automatic refunds. The emergency route uses [Lagos State emergency lines](https://www.lagosstate.gov.ng/services/disasters_emergencies).

## 16 December 2026 · Project 1.7

Retain the two-way private account model, management-only imports, enterprise controls and planned Gas and Audit divisions. The new direction advances Abuja research, not launch eligibility. Maintain separate pipeline, delivered CNG, station and LPG records. Require a documented day-90 decision and independent review of any provider-facing use. No NNPC partnership, connected site, buyer commitment or confirmed cost advantage is claimed.

## 17 December 2026 · Project 1.8

Give Gas the second chapter of the public website design. Its prominence reflects planned services. Prepaid diesel in eligible Lagos State locations remains the proposed first pilot. Bulk LPG is a subsequent study. Keep Abuja natural gas discovery separate. A local cost illustration and temporary note let visitors explore without creating a lead or transaction. Revisit registration only after a separate decision on consent, retention and operations.

## 17 December 2026 · Project 1.9

Give existing and new partners equal visibility in Gas. Private Network is the default. Require a deliberate buyer decision for Marketplace or Hybrid, and supplier consent for discovery. Distinguish a draft enquiry from onboarding. Price software independently of any approved introduction. Keep the v0.20 files as historical snapshots. PRD v0.21 and GS17–28 document the expanded deferred work. No change to launch sequencing or live permissions.

The working tree takes precedence over starter defaults for local configuration, the animated website, geographic policy and prior test evidence. The [reconciliation](UPGRADE_1_7.md) lists the new scope by milestone. Keep the original research templates private. Only the synthetic examples in the static site belong in the public build.

## 16 December 2026 · Diesel controls before M7

Preserve existing approvals and private records. A new request uses separate corporate requester and approver identities. Revalidate grants and site controls before action. Lock monthly commitments per organisation. Sealed rounds need an independent declaration at opening. Management history remains separate from payment reconciliation. Both sides confirm the same site and supplier statement digest, with decisions outside the digest. See [assumptions and limits](DIESEL_CONTROLS.md).

## 17 December 2026 · Reference kit 1.9.1

Integrated versions 1.8 through 1.9.1 into the standalone marketing site and reused its dialog, fonts, native scroll, diesel footage and Double L assets. Keep the shared Gas disclosure separate from chapter navigation. Expose only a local calculator in the disclosure. Preserve input assumptions, show exceptions, withhold unknowns and use the same metered output. The generated offline file contains its own scripts and assets. No new application service or dependency.

## 17 December 2026 · SITE v1.9.2

Use one public catalogue and the existing dialog renderer. Render unavailable services as plain list text. Give only the thirteen fictional examples and the standalone cost calculator a navigation target. A supplier can rehearse a buyer invitation without entering a contact or sending a message. Both businesses would independently confirm sites, existing terms and the records they may share. No access policy, milestone, fee, account or application contract changes.

## 21 December 2026 · Founder decision

All supplier participation and basic buying are free at launch. Never post, accrue or simulate a supplier liability, even for a new introduction, dispute closure, repeat order or historic approval. Preserve freight, tax, private terms and direct supplier settlement. Only buyer organisations can choose Business, Enterprise or contracted Enterprise Plus software. Keep onboarding, training and integrations separate. No live billing, public price, paid ranking or guaranteed savings.

Original v1.x handoffs are historical. The 26 delta IDs had no collisions. Use fixtures/buyer_policy.json for the catalogue and retain fixtures/policy.json for denial cases. Supersede any previous claim that an introduction is chargeable. Scope enabled seats to distinct internal people and physical sites to avoid double counting tanks. Buyer plan access is additional to core M0–6 rights.

## 21 December 2026 · Parallel local review

The founder authorised starting M8 locally while M7 physical acceptance stays open. Keep the [coverage desk](M8.md) isolated from public sample matching and live permissions. A second, area-only reviewer can check a creation or restore coverage without gaining financial or supplier-review authority. Suppress groups with fewer than three distinct fictional sites. Keep M9 and all external services gated.

## 21 December 2026 · Operational review and recovery

Separate source conditions from staff follow-up. Closing a review never mutates a payment, agreement or supplier status. A secondary simulated alert has its own retry key. Require role-scoped exports, local encrypted evidence and a restore into disposable databases. Keep the existing secret for verification. A permission-only rollback avoids decrypting stored evidence in place. Retain the [acceptance gaps](M8.md) until independent checks are available.

## 22 December 2026 · Enterprise v2.1

The founder removed all post-expiry access. Check contractual dates at use, independent of jobs and notifications. Preserve earlier verified milestone evidence. Keep subscription events, software documents, retained reviews and plan reminders separate from supplier finance. Use read-time in-app notices and explicit manual execution for queued simulation checks. The example corporate term is 30 days. DEMO-PLUS uses 25 sites and 80 users for the fictional agreement only. No paid price is public. No provider, external message, automated trial or actual settlement is enabled.

## 22 December 2026 · physical acceptance and ENT1

The founder postponed physical Android and iPhone acceptance to pre-launch and selected local ENT1 work. Keep W01–03 and LEPW03 pending. Browser checks continue. M8 acceptance, M9 founder review and pilot controls remain separate gates. ENT1 engineering can proceed in parallel in simulation only.

The first finance close is a buyer's internal statement of historical AGO purchases at one selected site. It does not confirm mutual terms for a counterparty. Existing bilateral workflows remain authoritative for shared records. Use two different authorised users. One proposes a budget and prepares the records, the other reviews the budget and signs the version. Store dates in UTC and display decisions in WAT. Protect the evidence with the existing simulation journal key and an append-only revision chain. No new phone permissions, supplier message, approval of a purchase or payment follows.

## 22 December 2026 · Portfolio scope

Use existing signed site statements as the sole source of consolidated results. Require human review of converted Excel rows and batch recipients. A grant is bound to a named, seated site recipient and one signed document. No transferable token, public export or automatic new account is created. Use a fictional directory for volume rehearsals and retain the ordinary bilateral workflow for actual demo identities. See [ENT1](ENT1.md).

## 22 December 2026 · Joint purchases and term churn

Use a single atomic cross-site draft and independent site approvals. Allocate whole kobo with largest remainders and deterministic site ordering. Keep contested amounts outside settlement. Bind the preview to current signed history and reject repeated sources. Count expired paid terms without a timely confirmed successor as lapses, including a later reactivation. Keep modelled software amounts separate from booked revenue. The [90-day trial](ENT1.md) uses synthetic transactions only.

## ENT2 · Local historical evidence

The founder selected local operating controls after the ENT1 engineering rehearsal. Keep formal approvals and provider gates separate. Use completed Lagos months, whole litres, verified intervals and a declared inventory rate. Transfers require both site grants and separate evidence references before either balance is entered. Human review can escalate, resolve or reopen a case by appeal. No automatic loss estimate, payment, accusation or dispatch. Board totals remain unknown when the contributing sites lack evidence. See [ENT2](ENT2.md).
