# Delivery plan

[Gas buyers and suppliers](docs/GAS_MARKETPLACE.md) defines the deferred application work. The [v1.9 upgrade](GAS_BUYER_SUPPLIER_PROMPT.md) updates the website and docs independently of M0–M9.

The sequence below is for a simulated product. A milestone is complete when a reviewer can reproduce its result from a clean checkout, including negative tests, with changes documented in STATUS.md. Each slice includes its screens, server enforcement, migrations, fixtures, accessibility and tests. Add pending IDs to the board as you work. Numeric requirements are indexed in requirements.csv. Untagged context and tables in the PRD still apply.

## Geographic scope across milestones

Phase 1 targets Lagos State, Nigeria. Phase 2 covers Abuja and Port Harcourt. Phase 3 covers other commercially viable Nigerian cities. Each market requires independent local validation. No phase grants permission to trade. The Lagos preview is already available in the M0 simulation. Complete site permissions and verification under ZN01 in M1, request-time matching under ZN02–03 in M3 and audited zone management under ZN04 in M8.

## Website build and application sequence

See [BUILD_PROMPTS.md](BUILD_PROMPTS.md) for the implementation prompts. SITE packages and tests the standalone marketing website independently. It does not change the M0–M9 dependency chain. The combined first build requests SITE and M0. Later stages require their own checks.

## M0 · Runnable local foundation

Read §§1, 14–16, 46–47. Follow docs/ARCHITECTURE.md. Create apps/web and apps/api in place using an npm workspace and Python virtual environment. Supply compose.yaml for local PostGIS, initial migration, idempotent seed, isolated test DB, example environment setup with generated local secrets, checked-in dependency locks and smoke tests. The server must reject any mode except simulation. Use only local adapters. Seed at least two independent organisations and fictional demo identities. No arbitrary user impersonation endpoint.

Deliver a branded responsive landing page with a persistent Simulation badge, Lagos State diesel pilot with site-dependent coverage, disabled future services, real API health and DB readiness indicators, and a visible unavailable state if the API stops. Never label sample metrics as results. No nonfunctional primary action. Provide documented start, health, test, stop and migration commands. Verify two seed runs produce no duplicates, a missing secret fails clearly, unavailable DB fails readiness and external sends are impossible. Run a browser smoke test at 360 px and desktop. Leave later sign-in and procurement for M1 onward.

## M1 · Identity, scope and permissions

Depends on M0. §§3, 8, 14, 46–47. Implement ZN01 for multiple Lagos State sites and supplier zones. Implement simulated OTP challenges with a local inbox, sessions, sign-out, site switcher and memberships. Add scoped operations MFA rehearsal, supplier register, approval history, service areas, expiry checks, policy records and audit. Prove an expired supplier cannot quote and cross-company access fails immediately after revocation. Simulate all clearance combinations without enabling real traffic.

## M2 · Private relationships and terms

Depends on M1. §§4–7. Build two-way invitation, verified consent, revocation, one relationship per pair with site-level terms, versioned agreements, attachment handling and records-only access. Demonstrate invitation expiry, historical balance sharing by selection, exclusivity and Net 30 conflict. Neither party can activate an agreement alone.

## M3 · A diesel request and competitive offers

Depends on M2. §§3, 7–8, 29. Apply ZN02–03 and the [coverage cases](docs/COVERAGE.md). Deliver form-based new buyer discovery, supplier-only, marketplace and hybrid requests. Implement private quote entry, versioning, deadlines, deterministic comparison and approval preview. Demonstrate hotel fixture B and a second restricted site where only A can respond. No automatic invitation. A user can retry or change mode after explicit review.

## M4 · Approval through delivery

Depends on M3. §§9–11. Implement atomic award, supplier confirmation, expiry, cancellation, fresh replacement and supplier-only job updates. Add buyer transfer report and supplier confirmation before simulated dispatch. Capture ticket, recipient acceptance and discrepancies. Demonstrate a replayed approval, a missed confirmation and 570 L received on 600 L ordered. Stop duplicate bookings and platform dispatch.

## M5 · Finance, evidence and reporting

Depends on M4. §§2, 7, 10–13, 17. Add history imports, invoice verification, allocations, credit notes, ageing, reminders, quality cases, redacted CSV export and monthly summaries. Keep buyer software simulations separate. Test that even an old approval produces no supplier liability or posting. Supplier credit applications and automated recovery stay off.

## M6 · Ask LitravaEnergies

Depends on M3–M5. §§13, 27–30. Implement the fixture-backed assistant in buyer, supplier and Help views with factual answers, source links, case handoff and draft previews. Share the exact same domain functions as forms. Check AI01–06, CH01–09, CT01–08, EN04 and T05, including access revocation. No external model is needed to demonstrate the workflow.

## M7 · PWA reliability

Depends on M1–M6. §§14–16. Complete installation experience, keyboard review, safe offline drafts, update handling, refresh after connection loss, opt-in channels and simulated notification fallback. Test a lost response, same-key retry, shared-device sign-out and stale service worker. Demonstrate unavailable actions without connectivity. Use the device matrix in docs/TESTS.md.

**22 December 2026 · scheduling decision.** Physical Android installation and TalkBack, iPhone installation and VoiceOver and the remaining physical checks move to pre-launch acceptance. W01–03 and LEPW03 remain open. Keep browser, accessibility and reconnect regression checks in development. No pilot or production release can bypass device acceptance.

## M8 · Operations and launch rehearsal

Depends on M1–M7. §§14, 17–18, 30, 46–48. Implement ZN04 zone controls and demand reporting. Finish staff queues, audit export, dashboards, expiry pause, scoped restoration, backup rehearsal and CI. Test every RG case across channels. Build a scorecard separating fictional activity from any future observations. Keep all customer-facing services offline. Output a dated gap report and test evidence with owners.

## M9 · Founder acceptance of the demo

Depends on M8. Run the script in docs/TESTS.md from a fresh database. Resolve critical defects. Reconcile requirements.csv against tests. Review all 48 PRD sections, deferred work and open decisions. Prepare a local demo walkthrough and distinct recommended next steps for validation and product work. Never publish, change mode or enable any live service as part of this step.

## Separate workstreams

A1/A2/A3, F1/F2/F3 and G1 are defined in [Expansion](docs/EXPANSION.md). A1 research can run with fictional records alongside diesel when explicitly requested. LPG is the next proposed purchasing study. F1 follows the LPG decision. AB0 is independent of both. The proposed 90-day business pilot is independent of this engineering sequence. No time estimates or approvals are implied.

## Longer term · Solar

Solar has no scheduled milestone or dependency in this plan. Completing the existing phases does not start solar work. Revisit only when the founder requests a separate brief.

## Additional requirements · 1.7

The earlier M0–M6 results apply to the scope tested at the time. Review the [remaining v1.7 requirements](docs/UPGRADE_1_7.md) before advancing. Include the assigned PN, AU and EN rows from requirements.csv at M1–M9. Verify private scope in M1, reciprocal invitations in M2, sealed competition in M3, independent approvals and receipts in M4, outside reconciliation in M5, assistant permissions in M6 and revocation, restoration and combined walkthroughs in M7–M9.

| Track | Entry and deliverable |
| --- | --- |
| E1 | After M9 and an enterprise decision, simulate portfolio invitations, controlled close, auditor access, history and provider scope |
| E2 | After E1, one staged import, balanced journal preview, isolation, capacity and recovery checks |
| GAS0 | GS01, GS17, GS28. Two-sided Lagos discovery and interest boundaries, separate from Abuja |
| GAS1 | GS02–06, GS18–20. After M9 and selection, verify each side, invite privately and reconcile LPG weights |
| GAS2 | GS07–09, GS23–26. After GAS1, five-plant planning, movements, margins, credit, sales, receivables and reorder review |
| GAS3 | GS10–13, GS21–22, GS27. After GAS2 and separate selection, three sourcing modes, private quote revisions and free suppliers |
| GAS4 | GS14–16. Deferred CNG, generation and industrial studies. Use AB1 learning where permitted. |
| AB0 | Independent Abuja discovery plan, AK01–03. No dependency on M9, GAS3 or Fleet. |
| AB1 | Isolated models after scope review, AK04–10. No actual introductions or combined buying. |
| AB2 | Review evidence and document decision, AK11–12. No automatic rollout. |

## SITE · v1.9.1 acceptance

The four-chapter experience, local calculator and fictional scenarios belong to SITE. The new GS17–GS28 rows extend the deferred scope identified in GAS_BUILD_PROMPTS.md. No change to the M0–M9 sequence, account entitlements or release gates follows from these examples.

## Enterprise 2.1 · separate acceptance gates

All supplier participation and basic buying are free at launch. Never post, accrue or simulate a supplier liability, even for a new introduction, dispute closure, repeat order or historic approval. Preserve freight, tax, private terms and direct supplier settlement. Only buyer organisations can choose Business, Enterprise or contracted Enterprise Plus software. Keep onboarding, training and integrations separate. No live billing, public paid amount, paid ranking or guaranteed savings.

M7 adds the buyer entitlement boundary and W01–W10 alongside the SITE estimator. Preserve M8 operations and M9 founder acceptance and all release gates. Map the existing E1 portfolio work into ENT1, and E2 file staging into ENT1 with provider and recovery work in ENT3. Preserve every earlier ID and prerequisite.

| Phase | Depends on | Acceptance |
| --- | --- | --- |
| ENT1 · finance close | Local simulation selected on 22 December 2026. See [site allocations, workbook imports, bulk invitations, grant checks and the historical rehearsal](docs/ENT1.md). Formal acceptance still requires M9 and reviewed pilot controls. | Close a month with existing vendors only. Prove budgets, maker separation, buyer-private CSV/Excel imports, mutual terms, invoice, PO, receipt, credit and payment matching, ageing, cases, scoped AI citations with equivalent forms and controlled exports. Prove signed savings and reversals with no overlap. |
| ENT2 · operating controls | [Local simulation selected](docs/ENT2.md). Formal acceptance requires ENT1, data quality and sector approval. | Reconcile tanks, generator hours, transfers, maintenance, existing card spend and mileage. Show a 20 L variance as a review signal. Reject undefined ratios. Verify the board pack against scoped source records. |
| ENT3 · integrations | ENT2, contract, security and provider decisions | Isolate each ERP, sensor, telematics, SSO and group grant. Test sibling denials, expired credentials, duplicate imports, audit and recovery before considering connection. |

Use [the integration tests](docs/ACCEPTANCE.md). No release follows automatically.

### Pricing and access · v2.1

PRD v0.23 and LEPA01–12 govern pricing. Show Free at ₦0, Business and Enterprise with Request pricing, and Enterprise Plus with Custom pricing. Keep interview figures internal. Confirmed premium terms end immediately at the exclusive UTC end. Recheck protected reads, writes, AI, jobs and reconnects. Preserve fuel agreements, ordinary orders, history, disputes and free supplier access. No live trials, payments or messages.
