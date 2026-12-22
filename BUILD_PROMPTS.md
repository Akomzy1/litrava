# LitravaEnergies build prompts for VS Code

For just the desktop and mobile Gas dropdown, use [GAS_DROPDOWN_PROMPT.md](GAS_DROPDOWN_PROMPT.md).

**For an existing site** use [the v1.9.1 Gas buyer and supplier prompt](GAS_BUYER_SUPPLIER_PROMPT.md) to merge the marketing changes and supporting requirements. Keep any existing application progress and local build tooling.

Open the full LitravaEnergies folder in VS Code. Save this file alongside AGENTS.md if you are adding it to an earlier project. Choose a starting prompt below and paste its entire text block into Codex. Each block refers to the project files already in your workspace.

Phase 1 targets Lagos State, Nigeria. Phase 2 covers Abuja and Port Harcourt. Phase 3 covers other commercially viable Nigerian cities. Each market requires independent local validation. No phase grants permission to trade. Retain the existing M0 comparison, multi-site entry and historical Lekki test case. Never gate delivery on a district name.

**What exists today** — The four-chapter website in website/ works locally with illustrative data. The simulation including M7 controls, API and PostGIS database run locally. Check STATUS.md and the new requirements before choosing a prompt. Follow docs/LOCAL.md to start them. Reuse the existing implementation and run its checks when repeating the first build. Running a document check alone cannot establish that any service works.

| Your goal | Start here | What you should be able to try |
| --- | --- | --- |
| Build both foundations | **First build** | Open the marketing site and a separate application connected to the API and database |
| Package the existing website only | **SITE** | Preview a clean static build without starting a database |
| Start the application only | **M0** | Check real service status, stop the API and see the unavailable state |
| Continue after M0 | **M1–M9** in order | Build one complete user journey at a time |
| Existing checkout or Abuja work | [Abuja prompts](ABUJA_BUILD_PROMPTS.md) | Upgrade, AB0 preparation, AB1 models and AB2 decision |
| LPG work | [Gas prompts](GAS_BUILD_PROMPTS.md) | Website and deferred GAS0–4 stages |
| Prepare for future hosting | **Hosting review** | Inspect the proposed infrastructure and outstanding decisions without spending money |

The first build runs SITE and M0. Skip the individual SITE and M0 prompts if both already passed. M0 covers the technical foundation. Sign-in begins at M1, quote comparison at M3, the assistant at M6 and installable PWA behaviour at M7.

## First build

```text
Read docs/ABUJA.md, docs/ENTERPRISE.md and docs/GAS.md. Preserve the Gas chapter, private network and energy examples. Keep Lagos diesel as the only proposed launch. Separate research from ordering. Do not activate gas or start AB0–2.
Read BUILD_PROMPTS.md in this project root. Follow its working agreement. Implement SITE and then M0 now, including their checks, using the existing website, brand assets and architecture. Make the code changes, run the project and fix failures. Keep the marketing site and procurement application separate. Reuse working files and preserve my changes. If one part is blocked, complete independent work and report the exact blocker. Give me the tested local URLs, setup and restart commands, evidence for each acceptance check and a short walkthrough. Stop before M1. Keep all business activity simulated. Do not deploy, publish, contact anyone or commit.
```

## Working agreement

Apply this section to each implementation task below.

1. Read AGENTS.md, STATUS.md, BUILD_PLAN.md, README.md, SKILL.md and the relevant PRD requirements, including §§1, 14–16 and 46–47. Check nearer instructions in the target folder. Inspect the current implementation and working tree. Preserve unrelated changes and existing lockfiles. Keep scope to the named task.
2. Run `python tools/verify_kit.py` and `python tools/verify_brand.py` from the root. Use the available Python 3 command. Check prerequisites for the requested work. The proposed M0 environment uses Node.js 24, npm, Python 3.12 with venv and Docker Compose v2. Reuse compatible installed tools and record actual versions.
3. Implement the feature end to end. Follow docs/ARCHITECTURE.md, docs/API.md, docs/DATA_MODEL.md, docs/WORKFLOWS.md and docs/TESTS.md where applicable. For M1–M9 check prior dependencies and fix incomplete prerequisites within scope before relying on them. Read the named milestone in BUILD_PLAN.md and its requirements.csv rows. Keep the project runnable between tasks.
4. Use the approved Double L and local brand assets. Follow BRAND.md and docs/EXPERIENCE.md. Use DESIGN_PROMPTS.md for visual detail. Keep marketing examples separate from application data and calculations. Never copy website/demo.js into the API. Keep the simulation label visible throughout the application.
5. Use only fictional data, local adapters and loopback services. Never deploy, provision cloud resources, send messages, make payments, issue credit or enable live integrations. Independent suppliers sell, invoice and arrange delivery. Buyers pay suppliers directly. Keep gas, PMS and aviation as previews except in explicitly selected isolated simulations. Preserve all release restrictions.
6. Run appropriate unit, database, API, browser, accessibility, lint, type and build checks. Exercise negative cases and fix failures. Report each check as passed, failed or untested. Never replace an unavailable dependency with a fake passing check. If blocked, complete independent tasks and state which verification remains.
7. Update README.md with tested commands, STATUS.md with evidence and open gaps, and docs/DECISIONS.md with material choices. Update requirement status only with a passing test reference. Report files changed, exact URLs, what to click, how to stop services safely and the next unfinished task. No commits or pushes.

## SITE · Website infrastructure

```text
Verify Private network, Enterprise and Gas through desktop and mobile navigation. Follow GAS_BUYER_SUPPLIER_PROMPT.md for the four chapters, four buyer, supplier, management and energy actions, six proposed gas services, LPG receipt and interactive energy comparison. Keep the Abuja study separate from availability. Run node tools/verify_gas_site.cjs after rebuilding the portable preview.
Implement SITE using the working agreement in BUILD_PROMPTS.md. Work from website/index.html, style.css, story.js, energy.js, gas.js, demo.js and local assets including assets/gas.webp. Read website/AGENTS.md, website/design/REFERENCE.md and website/qa/CHECKS.md. Preserve the working design, fictional interactive demos, offline preview and reversible journey from the diesel terminal through the LPG terminal and fleet traffic to the aircraft engine. Keep the tanker and tanks unbranded, use no identifiable landmarks and preserve the Lagos pilot label.

Create a repeatable static build with Python standard-library tools or the existing project tooling. Add build, preview and test commands at the project root and VS Code tasks for them. Document the commands. Prefer tools/build_site.py, tools/preview_site.py and tools/test_site.py for this project. Use a fresh dedicated output directory such as dist/site. Build from source, preserve relative paths, include the required font and runtime licences and keep the portable single-file export separate. Serve only the static output on 127.0.0.1:4500. Never serve the repository root.

Use an explicit list of public files. Exclude private documents, fixtures, environment files, source maps containing private data, test data and internal scripts. Verify every local CSS, JS, font, image and favicon resolves. Add a useful missing-page response, page title, description, accessible headings, skip navigation where helpful and a readable fallback for visitors without JavaScript. Keep the preview out of indexing. Omit invented domains, testimonials, analytics and external sign-up forms.

Build twice and compare the file lists and hashes. Test an unavailable asset in an isolated copy and show the build detects it. Verify that the root PRD, .env and private fixtures cannot be fetched from the preview. Exercise all chapter controls, reverse scrolling, keyboard access, reduced motion, dialog dismissal, mobile layout and all four sectors and their sample calculations in website/qa/CHECKS.md. Check the standalone HTML still works offline. Save the commands and results. Leave the application milestones unchanged.
```

**Founder check** — The site should open independently on port 4500. In the comparison demo, 600 L by 3 pm WAT selects B at ₦766,000. A noon deadline returns no eligible offer. Confirm the controls still work after returning from aviation.

## M0 · Application, API and database

```text
Keep integer-litre diesel compatibility. Isolate exact LPG mass, reference-specific gas units and net metered kWh in tested value types. No research record can unlock ordering or leak through a public API.
Implement M0 using the working agreement in BUILD_PROMPTS.md. Build the actual local foundation described in BUILD_PLAN.md and docs/ARCHITECTURE.md. Keep website/ intact. Inspect existing files before scaffolding. Do not overwrite the root or create another project folder inside it.

1. Create or extend the root npm workspace. Under apps/web build Next.js App Router with React, strict TypeScript, Tailwind and accessible shadcn/ui components. Use the approved logo, local fonts and tokens. Add the branded simulation home for Lagos State with site-dependent availability, clear future-service labels, working refresh and a useful unavailable state. Use port 3000 by default. Keep the marketing UI and private application separate.

2. Under apps/api set up FastAPI, Pydantic, SQLAlchemy, Alembic, pytest and Ruff using a Python virtual environment. Use port 8000 on loopback. Implement GET /api/v1/health for process status and GET /api/v1/ready for a bounded real database and migration check. Return 503 when unavailable without exposing configuration. Export OpenAPI, generate typed web responses and check for schema drift. Proxy /api/v1 through the web server. Display real API and database results with loading, retry and disconnected states. Never hard-code healthy status.

3. Create compose.yaml for local PostgreSQL with PostGIS, a health check, named storage and loopback binding. Separate the migration owner, restricted API user and disposable test database. Add an initial migration for the minimal organisations, identities, sites and service zones needed for M0. Add an idempotent seed with two independent organisations and synthetic records. Run migrations explicitly. Preserve existing data. Do not reset a database unless it is positively identified as a disposable test database.

4. Respect .env.example (local.defaults in a source export) and add a safe local setup command to generate missing secrets in ignored files without overwriting existing values. Reject missing required secrets, non-simulation modes and external business providers. Keep secrets out of browser assets and logs. Restrict the demo to local adapters. Do not implement sign-in, real orders, external AI or payments in M0.

5. Lock dependencies. Implement the root npm scripts dev:web, lint, typecheck, test:web, test:e2e and build. Support the API and migration commands in docs/ARCHITECTURE.md. Provide VS Code tasks and tested setup, start, stop, restart, health and troubleshooting instructions. Keep persistent volumes when stopping. Identify which commands were tested on the available OS.

6. Prove a clean setup, migration, two seed runs with unchanged counts, missing-secret rejection, disabled external sends, live-mode rejection and healthy endpoints. Stop the isolated database and confirm the API stays alive while readiness returns 503. Restore it, stop the API and verify the UI reports an outage, then restore the stack. Run Playwright at 360 px and desktop, the production build, lint, types, web tests, API tests and schema checks. Record actual results and the local URLs. Stop after M0.
```

**Founder check** — The application should distinguish an unavailable API from an unavailable database. The marketing site should still work if both stop. No login or transaction is expected yet.

## M1 · Sign-in and organisation access

```text
Read docs/ENTERPRISE.md and include EN01 site isolation in this simulated milestone. Keep AB and GAS stages separate.
Implement M1 only under the BUILD_PROMPTS.md working agreement. Read docs/COVERAGE.md and implement ZN01 with multiple fictional sites, zones and suppliers. Build simulated OTP sign-in, a local test inbox, secure sessions, authorised site switching, supplier eligibility and operations MFA rehearsal. Derive identity and roles on the server. Prove that a used code, revoked user, expired supplier and cross-organisation request are denied. Use two separate browser sessions. Record how to sign in as each fictional role without a public impersonation endpoint.
```

## M2 · Existing suppliers and terms

```text
Read docs/ENTERPRISE.md and include PN01–04, PN06 and PN09 including reverse invitations in this simulated milestone. Keep AB and GAS stages separate.
Implement M2 only under the BUILD_PROMPTS.md working agreement. Build two-way private invitations, expiry, consent, versioned site agreements and records-only access. Keep commercial terms separate from platform permissions. Demonstrate a buyer keeping an existing supplier, a rejected exclusive-marketplace request and a Net 30 agreement that cannot silently become a prepaid order. Verify one party cannot activate revised terms alone. Keep all invitations in the local outbox.
```

## M3 · Requests, matching and quote comparison

```text
Read docs/ENTERPRISE.md and include PN05 and EN03 sealed sourcing in this simulated milestone. Keep AB and GAS stages separate.
Implement M3 only under the BUILD_PROMPTS.md working agreement. Apply ZN02–03 to every site using fixtures/coverage.json and docs/COVERAGE.md. Test Mainland and Island sites, a suspended zone, overlap, capacity, minimums, payment terms, timing and service-specific fees. Withhold ambiguous charges for clarification. Build buyer discovery, supplier-only, marketplace and hybrid requests, reviewed recipient lists, private bids and a comparison screen. Enforce eligibility and quote versions in the API. Use integer kobo and litres. Show the full delivered cost, deadline and exclusion reasons. Verify fixtures/hotel.json, no eligible offers, an expired quote and an exclusive agreement. Prove suppliers cannot see competing bids. Stop at approval preview.
```

## M4 · Approval and delivery records

```text
Read docs/ENTERPRISE.md and include AU01–02 and EN02 independent controls in this simulated milestone. Keep AB and GAS stages separate.
Implement M4 only under the BUILD_PROMPTS.md working agreement. Build versioned approval, supplier confirmation, simulated payment reporting and acknowledgement, supplier-assigned delivery updates, acceptance and discrepancy handling. Prevent duplicate awards under simultaneous submissions and reject stale reviews. Demonstrate supplier timeout, fresh replacement consent and 570 L accepted against 600 L ordered. Open a 30 L case without an automatic refund or platform dispatch.
```

## M5 · Reconciliation and quality cases

```text
Read docs/ENTERPRISE.md and include PN07–08 and AU03–08 including outside statements in this simulated milestone. Keep AB and GAS stages separate.
Implement M5 only under the BUILD_PROMPTS.md working agreement. Build evidence, historical records, invoices, receipts, allocations, credit notes, ageing, quality review, monthly reports and scoped exports. Keep disputed amounts separate. Verify duplicate entries, unauthorised exports, legacy charge rejection and disputed deliveries. Demonstrate a confirmed adjustment with an audit trail. Do not move funds, guarantee quality or extend credit.
```

## M6 · Ask LitravaEnergies

```text
Read docs/ENTERPRISE.md and include EN04 source permissions in this simulated milestone. Keep AB and GAS stages separate.
Implement M6 only under the BUILD_PROMPTS.md working agreement. Follow docs/ASSISTANT.md and fixtures/assistant.json. Build buyer, supplier and Help conversations with a deterministic local adapter, permitted sources, matching explanations, draft review and simulated human handoff. Use the same server policies as forms. Test a new buyer’s shortlist, ambiguous quantities, revoked access, denied rival quotes and attempts to approve or pay in chat. Check AI01–06, CH01–09, CT01–08, EN04 and T05. Run the assistant acceptance matrix in docs/TESTS.md. Keep external model calls off.
```

## M7 · Installation and offline reliability

```text
Read docs/ENTERPRISE.md and include offline revocation and replay in this simulated milestone. Keep AB and GAS stages separate.
Implement M7 only under the BUILD_PROMPTS.md working agreement. Add the PWA manifest, supplied standard and maskable icons, scoped service worker, offline shell, permission-based limited drafts and safe updates. Never cache private HTML, APIs, messages, evidence or bids. Verify lost responses, same-key retries, sign-out cleanup, connection recovery, keyboard navigation and declined notifications. Demonstrate that no order submits automatically on reconnect. Report which actual devices remain untested.
```

## M8 · Operations, CI and recovery

```text
Read docs/ENTERPRISE.md and include EN05 integrity and restore in this simulated milestone. Keep AB and GAS stages separate.
Implement M8 only under the BUILD_PROMPTS.md working agreement. Implement ZN04 with audited zone activation, suspension and aggregate unmet demand. Complete operations queues, scoped staff views, audit exports and the simulated pilot scorecard. Add repeatable local quality checks and CI configuration for locked installs, migrations, types, schema drift, tests and builds. Do not enable hosted deployment or connect remote accounts. Rehearse backup and restore into an isolated database and verify record counts. Test the complete RG matrix across channels and issue a dated gap report with evidence.
```

## ENT1 local simulation · selected 22 December 2026

Continue the buyer-private monthly close under the existing simulation and Enterprise policy. Reuse membership, plan version, site grants and command audit. Exercise independent approval, duplicate imports, disputes, evidence retention, expiry and signed reversals. Keep the physical M7 matrix mandatory at pre-launch. Do not infer M9 acceptance, reviewed pilot controls, provider activation or live authority.

## M9 · Founder acceptance

```text
Read docs/ENTERPRISE.md and include all reciprocal invite and reconciliation regressions in this simulated milestone. Keep AB and GAS stages separate.
Complete M9 under the BUILD_PROMPTS.md working agreement. Run the founder walkthrough in docs/TESTS.md on a fresh isolated setup. Fix critical defects and repeat affected tests. Trace the requirements to real evidence. Report passed, failed, untested and deferred items separately. Deliver a walkthrough with URLs, fictional roles, actions, expected results and safe shutdown. Give a separate list of launch blockers. Leave live services disabled.
```

## Hosting review · Planning only

```text
Review the implemented system and docs/RELEASE.md. Write docs/HOSTING_PLAN.md for a future deployment decision. Distinguish static marketing hosting from the private web service, FastAPI, worker and managed PostGIS. Include a diagram, proposed domain and TLS setup, separate staging and production environments, secrets management, database migration order, backups and restore targets, logging and redaction, monitoring, budgets, release checks, rollback and named decision owners or unassigned roles. Explain which components are necessary at pilot scale. Clearly label assumptions and unresolved questions. Do not provision, purchase, change DNS, create credentials, publish, send data or enable real transactions.
```

## Resume an interrupted build

```text
Read BUILD_PROMPTS.md, STATUS.md and the actual working tree. Resume the last unfinished build task. Reproduce the first failing check, make the smallest safe correction and rerun affected tests. Preserve my edits, local data and completed features. Do not reset development volumes, bypass a denied action or count mocks as database evidence. Report remaining blockers and the exact next command. Stop at the original task boundary.
```

## Lagos State coverage · ZN01–04

```text
Read the working agreement, docs/COVERAGE.md and fixtures/coverage.json. Implement only the coverage requirements for the requested active milestone, ZN01 in M1, ZN02–03 in M3 or ZN04 in M8. Keep zones configurable and scoped by product, site and time. Exercise overlapping boundaries, conflicting fees, an inactive zone, no suppliers, quantity limits and a site switch. Test the exact boundary and a point just outside it. Ensure an unauthorised operations user cannot alter coverage. Preserve the existing Lekki hotel case. Do not activate real services.
```

## Aviation · Separate simulated work after an explicit request

Choose one prompt when the corresponding workstream is requested. The default first build excludes these.

```text
Implement A1 as an isolated fictional study using docs/AVIATION.md, fixtures/expansion.json and PRD sections 19–26. Start with AV01 and AV08–12. Test 10 controls and 10 altered copies with two examples per error type in section 26. Show traceable evidence, human corrections, partial credits and a repeat import. Keep AV16–20 reporting work separate from the initial experiment. Report measured results only. No invitations, external data, live messages, trading or finance.
```

```text
Build an isolated A2 design simulation using AV02–05, AV13–15 and AV21–24. Show airport credentials, buyer-selected suppliers, contract restrictions, timed availability evidence, private cost comparisons, budget approval and an assistant draft. Test the upfront versus deferred example, missing FX, expired credentials and a changed quote. Use synthetic decisions only. Deny every real action including a Jet A-1 order attempted through diesel channels.
```

```text
Prototype A3 reporting under AV06–07 and AV25 using fictional facilities. Separate airports, creditors and currencies. Test revoked access, duplicate invoice finance, shared exposure and reporting when finance is unavailable. Show the proposed partner role, fees, payment dates and limits. Do not call a provider, approve credit, accept funds or enable a real operation.
```

## G1 · Diesel intelligence and procurement controls

```text
Use the working agreement, docs/DIESEL.md, docs/COVERAGE.md, fixtures/operations.json and PRD sections 3–13 and 21. Implement G1 only as a local isolated simulation after checking dependencies. Exercise DX01–08 and IN01–04 with fictional inputs. Show sensor health, complete movements, hours, metered output, valuation, reserve and lead time. Suppress unsupported figures. Test an unexplained residual, price-history privacy, a participant leaving a group window and a changed departmental commitment. Keep independent supplier control, fresh approvals and no auto-ordering. Report test evidence.
```

## F1 · Existing cards and monthly reports

```text
Read docs/FLEET.md, docs/EXPANSION.md and PRD sections 31–34, 37, 40 and 44–45. Implement the isolated F1 simulation under the working agreement. Use redacted fictional statements, receipt and odometer review, assignment at purchase time, exception queues and monthly summaries. Prove repeated imports, partial fills, vehicle reassignment, reversals and missing evidence do not inflate spend or fabricate efficiency. Keep issuer controls disabled.
```

## F2 · Station and verification simulation

```text
Implement the separately requested F2 simulation using docs/FLEET.md and PRD sections 34–36 and 41–42. Use fixture-only providers. Compare stock freshness, branch acceptance, price and detour. Show the separate voucher and bank-card stages with no actual issuance or funds. Test an expired station report, missing independent readings and a mismatch. Respect work-hour privacy, driver responses, second review and appeal. Never accept a card debit as proof of delivery.
```

## F3 · Fleet operations and accounting

```text
Apply the working agreement and implement only the requested F3 simulation in FX01–11. Read docs/FLEET.md and docs/DATA_MODEL.md. Check F1 dependencies and use F2 data only where separately permitted. Demonstrate mileage reminders, comparable efficiency, route choices, forecasts, alerts, allowances, employee claims, reconciled ERP exports and a scoped assistant draft. Deny cross-company access and duplicate payment. Test opt-out, stale data, conflicting receipts, changed drivers and export retries. No real tracking, ERP writes, sanctions or payment controls.
```

## Enterprise and gas prompts

Use [Gas build prompts](GAS_BUILD_PROMPTS.md) for SITE-GAS, GAS0, GAS1, GAS2, GAS3 or GAS4. Use [Abuja build prompts](ABUJA_BUILD_PROMPTS.md) for an existing checkout or a selected research exercise. Keep research and commercial eligibility independent.

## E1 · Enterprise rehearsal

~~~text
After M9 and explicit selection, implement the E1 tracker rows only in simulation. Read docs/ENTERPRISE.md. Test 200 staged contacts, an expiring audit room, scoped roll-ups, historical statements, controlled close, reopening and offboarding. Prove no duplicate messages, data leaks or lost history. Record actual evidence and stop.
~~~

## E2 · Integrations

~~~text
After E1, rehearse EN08–09 using local synthetic files. Stage a read-only statement and balanced journal preview. Test collided IDs, idempotency, reversal, stale access, service failure, recovery and control totals. Never connect to external accounts. Record outcomes in STATUS.md and stop.
~~~

## M7 · v2.0 acceptance supplement

All supplier participation and basic buying are free at launch. Never post, accrue or simulate a supplier liability, even for a new introduction, dispute closure, repeat order or historic approval. Preserve freight, tax, private terms and direct supplier settlement. Only buyer organisations can choose Business, Enterprise or contracted Enterprise Plus software. Keep onboarding, training and integrations separate. No live billing, public paid amount, paid ranking or guaranteed savings.

Lead with “Cut fuel costs. Stay in control.” Use Estimate savings and Explore Enterprise alongside diesel quote access. Retain the six menus, cinematic chapters and Coming Soon labels. Follow docs/WEBSITE_AND_PROFILE.md and docs/SAVINGS.md. Keep the estimator local and ephemeral. Run node tools/verify_savings.cjs and node tools/test_savings.mjs.

Read docs/M7.md and docs/ARCHITECTURE_AND_CONTROLS.md. Exercise LEPW01–03, LEBM01–05 and LEWEB01–03. Require evidence at every gate. For ENT1–3 follow BUILD_PLAN and docs/ACCEPTANCE.md only after explicit selection.

### Pricing and access · v2.1

PRD v0.23 and LEPA01–12 govern pricing. Show Free at ₦0, Business and Enterprise with Request pricing, and Enterprise Plus with Custom pricing. Keep interview figures internal. Confirmed premium terms end immediately at the exclusive UTC end. Recheck protected reads, writes, AI, jobs and reconnects. Preserve fuel agreements, ordinary orders, history, disputes and free supplier access. No live trials, payments or messages.
