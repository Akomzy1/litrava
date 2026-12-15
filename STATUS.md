# Engineering handoff

**Current stage** - Project v1.4.2 and PRD v0.17.1. SITE and M0 now include the Lagos State coverage simulation. See the [geography change list](docs/GEOGRAPHY_CHANGES.md) and [coverage guide](docs/COVERAGE.md). See [Windows startup and checks](docs/LOCAL.md).

**Next application task** - M6 Ask LitravaEnergies, pending separate instruction. See [M5](docs/M5.md). See [M4](docs/M4.md). See the [M3 hotel rehearsal](docs/M3.md). See the [M2 rehearsal](docs/M2.md). M1 walkthrough and fictional accounts are in [Access rehearsal](docs/M1.md).

| Work | State | Evidence |
| --- | --- | --- |
| SITE | Verified locally | Static build, [browser checks](website/qa/CHECKS.md) and offline preview |
| M0 | Verified locally on PostgreSQL 17 and PostGIS | RG01, migration, seed, service tests and two-width outage drills below |
| M1 | Verified locally | B01, S01, ZN01, RG02 and RG03. See the M1 handoff below. |
| M2 | Implemented locally | Private invitation and agreement rehearsal. See boundaries below. |
| M3 | Implemented locally | Private quotes through approval preview. See the M3 handoff below. |
| M4 | Implemented locally | Simulated bookings, payment acknowledgements, delivery and discrepancy capture. |
| M5 | Implemented locally | Simulated invoices, evidence, reconciliation, cases and reporting. See the M5 handoff below. |
| M6-M9 | Planned | No work started |
| A1, A2, A3, F1, F2, F3, G1 | Deferred | Require a separate product decision |
| Live operations in all territories | Disabled | No documented clearance |

## Append after each work session

- Date, scope, requirement IDs and status (planned, in_progress, blocked, verified)
- Implemented paths and migration IDs
- Commands run, actual results and untested cases
- How the founder can verify the result
- Decisions, unresolved risks and next exact task

Maintain the individual rows in requirements.csv. A verified simulation never changes a release decision.

## 14 December 2026 · Double L identity and standalone website

Added the founder-selected Double L assets, design prompts, brand standards, PWA icon exports and local marketing prototype. No migration, application requirement or release status changed.

- Ran python tools/sync_brand.py, python tools/verify_brand.py and python tools/verify_kit.py successfully. Checked the website scripts with Node syntax checks. Reviewed the rendered seven-page PDF, including naira text.
- To review, open LitravaEnergies_Brand_Guide.pdf and website/LitravaEnergies_Preview.html. Compare the header, favicon and master logos. Use DESIGN_PROMPTS.md for focused design work.
- The latest identity is checked at file level. A new browser and physical-device pass, PWA install tests and legal clearance remain open. No procurement application tests were run. Next engineering task remains M0.

## 14 December 2026 · Project workflow

Added SKILL.md beside AGENTS.md and a matching project copy for Codex. README.md and START_HERE.md include a read-only test prompt. Run python tools/sync_skill.py after edits. The project checks verify the workflow copy and shortcut alongside the existing document, fixture and branding checks. No application stage or live release changed. Discovery in the founder’s VS Code installation remains untested.

## 14 December 2026 · Build prompt guide

Added BUILD_PROMPTS.md and linked it from the startup and delivery documents. The SITE tooling, M0–M9 application work and hosting review are instructions for future work. No new infrastructure was provisioned or started. Verified the project document, fixture and brand checks after extraction. Start with First build for SITE plus M0 or choose one separately.


## 14 December 2026 · SITE completed locally

Merged the v1.2 build guide and its six companion document updates. The website uses the approved Double L, a silent Higgsfield bridge clip, Scroll Craft, optional playback, three direct chapter buttons and local sample dialogs. Source changes cover website/index.html, style.css, story.js, demo.js, assets/lagos*.mp4, robots.txt, 404.html and tools/portable.py. The root tools, VS Code tasks, design notes and review evidence cover the build and handoff.

- Python 3.14.3 ran `python tools/verify_kit.py`, `python tools/verify_brand.py`, `python tools/build_site.py`, `python tools/test_site.py`, `python website/tools/portable.py` and `python tools/preview_site.py`. All passed. The three site tests cover reproducibility, the isolated missing asset and HTTP access. All 24 public files matched their originals. The running preview returned 404 for /PRD.md, /.env and /fixtures/hotel.json.
- Node 24.13.0 passed `node --check website/story.js` and `node --check website/demo.js`. Headless Chrome passed the demo, motion, no-script, keyboard and layout checks. See [the review notes](website/qa/CHECKS.md), [desktop](website/qa/desktop.jpg) and [mobile](website/qa/mobile.jpg).
- Start with [the local site](http://127.0.0.1:4500/) or [the offline preview](website/LitravaEnergies_Preview.html). Use Compare quotes, then Play journey. Stop the server with Ctrl+C. Restart with `python tools/preview_site.py`.
- The next application task is M0. Physical devices, screen readers, text-only zoom and public hosting remain untested. All website examples are simulated.

## 14 December 2026 - First build verification

**SITE** ran first. The document and Double L checks passed. The static build and test suite passed again, including two matching snapshots, missing-asset rejection and private-path isolation. Chrome exercised all three sample dialogs, chapter controls, the reverse bridge sequence, keyboard navigation, the no-script and reduced-motion views, offline file access and layouts across 11 widths. The marketing examples remain separate from the API.

**M0** uses apps/web, apps/api, infra/init.sql, compose.yaml, tools/setup_local.py, tools/schema.mjs, tools/check_stack.mjs and tools/windows_db.py. VS Code tasks and [local commands](docs/LOCAL.md) cover setup and recovery. The root package lock and apps/api/requirements.lock record the dependency versions. Generated OpenAPI and TypeScript live in contracts/openapi.json and apps/web/lib/api.d.ts.

- Windows PowerShell with Node 24.13.0, npm 11.6.2, Next.js 16.5.1, Python 3.12.14 for the API and Python 3.14.3 for the tools. Installed dependencies in a new venv and npm workspace. The pinned Python install and pip check passed. Repeating setup preserved the .env hash. A scan of 34 browser and contract outputs found no generated secrets.
- The isolated Windows PostgreSQL 17.11 and PostGIS 3.7.0 cluster uses 127.0.0.1:55433. Alembic reached 0001_foundation. Two runs of python -m app.seed produced identical counts of 2 organisations, 2 users, 2 memberships, 2 sites and 1 inactive service zone. No reset was used.
- python -m pytest -q passed all 17 tests against the separately marked test database. The tests cover geographic containment, migration revision, role grants, sanitised failures, missing secrets, disabled external providers and live mode. RG01 is verified by apps/api/tests/test_foundation.py::test_simulation_only. No sign-in, business mutation, send or payment route exists. Ruff passed.
- npm run schema:check, lint, typecheck, test:web (3 tests), build and start:web passed. Playwright with installed Chrome passed all 4 tests at 360 and 1440 px including keyboard refresh, disabled services, no external requests, independent indicators and retry.
- Real-service checks in tools/check_stack.mjs used the same widths with no request interception. Direct and proxied health and readiness returned 200. Stopping PostgreSQL left health at 200, readiness returned a sanitised 503 in about 2 seconds, and the page showed Database unavailable and Retry. Restart restored 200. With Uvicorn stopped, both proxy probes returned 502, the API was unavailable and the database was unchecked. The marketing URL remained accessible. Screenshots are local under .local/qa.
- Open [the website](http://127.0.0.1:4500/) and select Compare quotes. Check B at 766,000 naira and no eligible offers at noon. Visit [the pilot](http://127.0.0.1:3000/) and use Refresh. Check [health](http://127.0.0.1:8000/api/v1/health) and [readiness](http://127.0.0.1:8000/api/v1/ready). Keep the simulation badge visible.

Physical-device and screen-reader checks, macOS/Linux and live deployment were not performed. All business operations remain disabled.

## 14 December 2026 - Restart and environment

The restored Uvicorn API and production app passed the connected check again at both widths. The three local URLs use ports 4500, 3000 and 8000. The additional npm run dev:web smoke test used a temporary port 3001 to avoid disturbing the production preview. Its home and proxied readiness both returned 200. The temporary server was stopped.

Compose configuration validated with v5.1.2. The image pull and creation of the project volume and container succeeded. The Docker engine connection dropped before health could be verified. The Desktop update to 4.102.0 reverted to 4.70.0 after a file lock. No further update was attempted, in accordance with the founder's decision. Compose runtime health and migration remain unverified. Use the tested Windows database on 55433 as described in docs/LOCAL.md. No other database was reset or migrated. The initial npm install created package-lock.json. A second clean npm ci install was not run.

Final check: SITE, the app and process health returned 200. During Docker startup one direct readiness check returned 503. The next proxy check succeeded, followed by five successful direct checks (124 to 157 ms). On a busy machine wait for local services to finish starting, then select Retry. Docker Desktop later reported running. The app remains on the native database by request. The production preview is on 3000, with 3001 stopped. Git ignores .env, the cluster, .venv, node_modules and Next outputs.

## 14 December 2026 · Lagos State coverage

The founder changed the initial addressable market to Lagos State. Abuja and Port Harcourt follow in Phase 2, then other commercially viable Nigerian cities. Review PRD v0.16 and GEO01–05. The [file inventory](docs/GEOGRAPHY_CHANGES.md) lists the revision. The prior M0 counts and its health-only endpoint description above are historical.

The local PostgreSQL 17/PostGIS cluster on port 55433 reached 0003_demo_terms via 0002_coverage. Two explicit seed runs retained 2 organisations, 2 users, 2 memberships and 2 legacy sites. There are now 21 configured areas plus the original Lekki Phase 1 example, four fictional supplier profiles and 14 area-specific rules. All live activation flags remain off. GEO01 is verified for the preview. GEO02–04 cover simulations only until authenticated grants, supplier approval and procurement workflows exist. GEO05 records requirements for operations.

Ran tools/sync_skill.py, website/tools/portable.py, tools/build_site.py, tools/test_site.py (4 passed), tools/verify_kit.py and tools/verify_brand.py. Chrome checked the standalone and local marketing journey at 11 widths and the offline examples at 3 widths. Refreshed both review sheets. The coverage query returned one cold 503 during disk contention. Its transaction now allows six seconds while the existing readiness budget is unchanged. The API returned expected results for Yaba, Lagos Island, Lekki and Epe.

From apps/api, python -m alembic upgrade head, python -m app.seed twice, python -m ruff check . and python -m pytest -q passed (21 tests). From the root, npm run schema, schema:check, lint, typecheck, test:web (3 tests) and build passed. Type checking was repeated after Next rebuilt its generated routes. No real addresses, approved delivery polygons or inventory feeds were used. Physical-device and screen-reader checks remain open. M1 remains the next product milestone.

Chrome via npm run test:e2e passed all six tests at 360 and 1440 px after correcting the payment field locator and waiting for layout to settle. A separate width audit at 320, 360, 390, 768, 850, 1024 and 1440 px found no persistent overflow. Inspected the mobile and desktop Yaba results and updated marketing screenshots. Both skill files match byte for byte. The build snapshot and portable preview identify Lagos State. The 63 paths listed in the change inventory were present.

Ran node tools/check_stack.mjs with database-off, api-off and connected using the local Windows cluster. Real service interruptions returned 503 for readiness with PostgreSQL stopped and 502 at the web proxy with Uvicorn stopped. Neither showed example offers. Both services were restored. A cold startup briefly returned 503 on readiness and the catalogue. The final connected run returned 200 on the direct and proxied checks and displayed the Yaba comparison at both widths. If this machine is busy, wait for startup and use Reload areas or Retry. No Docker changes, live operations, deployments or new authentication milestones were required for this revision.

## 14 December 2026 · Project v1.4.1 and PRD v0.17.1

Merged the new archive into the working SITE and M0 tree. The [54-file inventory and walkthrough](docs/PROJECT_1_4_1.md) lists changes and expected results. Preserved the Lagos State rollout, 21 configurable areas, original Lekki examples, local media and service isolation. See [the requirement mapping](docs/DECISIONS.md). The supplied seven-division catalogue, service plans, examples, updated guide and long-term solar note are included. Solar has no website chapter or product implementation.

RG01 remains verified in simulation. ZN01–03 are partially implemented in the existing read-only comparison. The response now flags fee_review_required and excludes sellers with conflicting delivery charges. No new migration was needed. The native PostgreSQL and PostGIS workspace still uses 0003_demo_terms on 55433. ZN04, M1 and all later workflows remain pending. No change to release approvals, Docker or live permissions.

- Ran `python tools/sync_skill.py`, `python tools/verify_kit.py` and `python tools/verify_brand.py`. The copies match byte for byte. All 48 sections, 208 IDs, scenario checks, 14 design prompts and Double L checks passed.
- Ran `python website/tools/portable.py`, `python tools/build_site.py` and `python tools/test_site.py`. Five tests passed. Both website scripts passed `node --check`. With `python tools/preview_site.py` running, `node tools/test_preview.mjs` passed at 11 viewports with offline exercises at three widths. See [website checks](website/qa/CHECKS.md).
- From apps/api using its virtual environment, `python -m ruff check .` and `python -m pytest -q` passed with 22 tests on the isolated database. The overlap tests cover no valid fees, a partially valid shortlist, equal fees, minimum volumes and boundary inclusion. The running API also returned the expected results for the overlap and Yaba pins.
- Ran `npm run schema`, `npm run schema:check`, `npm run build`, `npm run lint`, `npm run typecheck` and `npm run test:web`. All passed including three web tests.
- Ran `node tools/check_stack.mjs connected` and `npm run test:e2e` with Chrome against the restarted API and production build on loopback. Both direct and proxied health and readiness endpoints returned 200. All six tests passed at 360 and 1440 px, including the fee warning and its removal after a site change. The browser outage tests simulated unavailable responses. The earlier physical service interruptions were not repeated.

No public deployment, external transactions or new approval flows. Review on physical devices, other browsers and screen readers remains open. The next application milestone is M1 when requested.

## 15 December 2026 · Project v1.4.2 marketing refresh

Integrated the supplied terminal and expressway artwork, Brand Guide 1.3, design prompts, website brief, Scroll Craft brief and skill updates. Reused the Double L, jet intake, native reversible scroll, chapter navigation, play and pause controls. The proposed Lagos State market, PRD v0.17.1, 208 tracker entries and all application milestones remain unchanged. See [the review sheets and checks](website/qa/CHECKS.md).

One authorised Higgsfield Seedance 2.5 generation used the supplied diesel still and an 80-credit quote. The silent five-second H.264 exports at 1600 × 680 and 960 × 408 have 120 frames each. FFmpeg decoded both successfully. The large-screen file is 1,548,482 bytes, the mobile file 695,413 bytes. The independent application still uses its original static bridge image. The Day 1 video stays unchanged.

Ran python tools/sync_skill.py, node --check for website/story.js, website/demo.js and tools/test_preview.mjs, python website/tools/portable.py, python tools/build_site.py, python tools/test_site.py (five passed), python tools/verify_brand.py and python tools/verify_kit.py. Checked both copies of the skill and compared embedded assets with source and loopback responses. The site build serves 24 files. Old bridge files and private production footage returned 404.

Ran python tools/preview_site.py and node tools/test_preview.mjs. Chrome passed all 11 viewport checks, the missing film test, offline exercises at three widths and reverse playback. From [the site](http://127.0.0.1:4500/) use Play journey, scroll back, then choose Explore Diesel. The app and API returned ready in simulation. The application suite was not rerun for this website-only change. Physical phones, assistive technology and other browser engines remain unverified. Nothing was deployed. M1 remains the next separately requested milestone.

## 15 December 2026 · M1 local access rehearsal

- Migrations 0004_access through 0006_session_idle applied on Windows PostgreSQL 17 with PostGIS on port 55433. The seed produced five organisations, ten fictional identities and memberships, four sites and 22 zones including the legacy polygon. Two M1 suppliers have service-area snapshots. Public comparisons remain independent. No live zone, external message, charge or deployment.
- Run the [Windows startup commands](docs/LOCAL.md) and [workspace rehearsal](docs/M1.md). Existing dependencies suffice. The earlier M0 database permissions describe the original revision. Current access is limited by application policy and database column grants, with no reading of site pins by the API role.
- In apps/api with DB_PORT=55433, ran python -m alembic upgrade head, python -m app.seed, python -m ruff check . and python -m pytest -q --tb=line using the existing virtual environment. All 28 tests passed including six in tests/test_access.py. Two connection timeouts during a concurrent build cleared on rerun. Pytest could not write its optional cache in the sandbox.
- From the repository root ran npm.cmd run schema, schema:check, lint, typecheck and test:web. The generated contract matched, lint and types passed, three component tests passed. Type checking was repeated after Next regenerated the files removed by its clean build.
- Changes cover apps/api/app/{config,main,seed,seed_access,identity,workspace,register,domain/eligibility}.py, migrations 0004–0006, tests/test_foundation.py and tests/test_access.py, contracts/openapi.json, apps/web/lib/api.d.ts, apps/web/app/{page.tsx,globals.css,workspace,api/v1/access}, components/{workspace,register}.tsx and tests/{pilot,workspace}.spec.ts. Documentation changes are README.md, STATUS.md, requirements.csv and docs/{API,COVERAGE,DECISIONS,EXPERIENCE,LOCAL,M1,TESTS}.md.
- All roles, credentials, local MFA steps and founder/counsel records are fictional. No genuine second factor, uploaded evidence, general registration or live permit validation. Approval exercises persist in the demonstration database. No M2 relationships, awards, orders, driver operations or fee processing. Next milestone is M2 after separate instruction.

### M1 browser and build evidence

Ran npm.cmd run build and npm.cmd run start:web, then node tools/check_stack.mjs connected and npm.cmd run test:e2e with PLAYWRIGHT_CHANNEL=chrome. API and proxy health and readiness returned 200. All ten browser tests passed at 360 and 1440 CSS pixels, including a keyboard site change, a second isolated browser context, cross-company denial, operations MFA, a scoped evidence read and a denied dispatcher check. The first run surfaced a lazy image loading race and a selector matching the framework announcer. The tests now scroll images into view, check each load and scope error assertions to the main region. Inspected sign-in and team screenshots. Physical devices, screen readers and other browser engines remain unverified.

Ran python -X utf8 tools/verify_kit.py and python -X utf8 tools/verify_brand.py successfully. The static website, marketing preview, original Double L and both project skill files are unchanged. Sign in at [the workspace](http://127.0.0.1:3000/workspace) with 00000000001. Stop individual foreground servers with Ctrl+C before stopping the native database via python tools/windows_db.py stop at the repository root.

## 15 December 2026 · M2 private relationships and terms

Start with [the two-browser guide](docs/M2.md). Use 00000000001 and 00000000005. M2 preserves M1 and the public comparison. The local outbox never sends an external invitation. There is no new marketplace listing, live credit, quote, order, payment or deployment.

- In apps/api with DB_PORT=55433 and the virtual environment active, ran python -m alembic upgrade head and python -m app.seed twice. Both runs kept five organisations, ten memberships and four sites. Migration 0007_relationships adds the private outbox, relationship scope, explicit signatory grants, immutable documents, signatures, disputes and historical records.
- Ran python -m ruff check . and python -m pytest -q -p no:cacheprovider --tb=line. All 35 tests passed, including seven M2 tests. The suite covers the exact seven-day cutoff, replaced and revoked proofs, wrong party, duplicate invitations, denial of unauthorised history and exports, bilateral consent, credential failure, a disputed balance, original attachment retention, future amendments, exclusivity after disconnect and Net 30. Two earlier PostgreSQL startup timeouts under simultaneous builds prompted a test-only connection timeout adjustment.
- Record evidence against I01–08 and A01–12 in requirements.csv. I02, A04, A07, A08 and A10 remain partially verified. The closed roster covers existing accounts. General registration, legal termination, linked orders, live price references, conflict checks against actual quotes and reapproval of pending quotes are outside this rehearsal. Unsupported contracts are retained privately. A proposed amendment never replaces signed terms without both signatures.
- Backend changes are apps/api/app/{db,register,seed,workspace,relationships,domain/terms}.py, migrations/versions/0007_relationships.py and tests/{test_foundation,test_relationships,browser_server}.py. Frontend changes are apps/web/components/{workspace.tsx,relationships.tsx,relationships.css}, app/api/v1/access/[...route]/route.ts and lib/api.d.ts. Other changes are contracts/openapi.json, fixtures/m2/*.txt, tools/test_relationships.mjs, requirements.csv, README.md, STATUS.md and docs/{M1,M2,LOCAL,DECISIONS,API,TESTS}.md. No changes to brand assets or portable marketing site.
- The [standard startup guide](docs/LOCAL.md) includes migration and restart instructions. Stop foreground services with Ctrl+C before running python tools/windows_db.py stop at the repository root. The isolated rehearsal API must be stopped before returning to the demo. No automatic server startup, signatory grant or published credentials outside the local workspace.

### M2 verification

- Built and started the web app with npm.cmd run build and npm.cmd run start:web. Ran the isolated tests.browser_server and node tools/test_relationships.mjs with Chrome. Checked the 360 px supplier screen and 1440 px buyer screen. The first rehearsal encountered a storage timeout. A later attempt downloaded history but reported an unnecessary post-download refresh failure. Set an explicit rehearsal transaction and local SQL statement timeout, removed the redundant fetch, rebuilt and repeated from scratch.
- The entire rehearsal passed including invitation privacy, consent in the second profile, selective sharing, dispute, exclusive marketplace denial, two signatures, a pending amendment, records-only Net 30, export and disconnection. Stopped the rollback server and restarted the ordinary simulation API at 127.0.0.1:8000. Read-only PostgreSQL checks confirmed zero relationships, term versions and historical items in both databases afterwards. No test trade or new signup is left in the workspace.
- Local simulation uses no real e-signing, verification provider, arbitrary uploads or public invitations. Browser checks use Chrome emulation. Physical devices, other engines and assistive technologies remain unverified.

Final checks on the ordinary demo passed. Ran npm.cmd run schema, schema:check, typecheck, test:web and test:e2e, Biome lint, node --check tools/test_relationships.mjs, node tools/check_stack.mjs connected, python -X utf8 tools/verify_kit.py and python -X utf8 tools/verify_brand.py. Three component tests and ten Chrome regression tests passed in addition to the isolated M2 walkthrough. The connected check retried the catalogue once during cold start. Health and readiness returned 200 through the API and the web proxy.

## 15 December 2026 · M3 diesel requests and private offers

Follow [the hotel rehearsal](docs/M3.md). Open the workspace as 00000000013 and select Harbour Hotel. Independent fictional suppliers enter private bids manually. No automatic invitation or switch of mode. Restricted Annex permits only Palm Quay. The approval preview cannot approve, book, charge or dispatch. M4 has not started.

### Changed files

- API under apps/api/app — procurement.py, domain/procurement.py, workspace.py, register.py, relationships.py, seed.py, seed_access.py and seed_procurement.py. Migration apps/api/migrations/versions/0008_procurement.py.
- Contracts and frontend — contracts/openapi.json, apps/web/lib/api.d.ts, apps/web/app/api/v1/access/[...route]/route.ts and apps/web/components/{workspace.tsx,procurement.tsx,procurement.css}.
- Tests and handoff — apps/api/tests/{test_foundation.py,test_procurement.py}, tools/test_procurement.mjs, apps/web/tests/workspace.spec.ts, README.md, STATUS.md, requirements.csv and docs/{API,COVERAGE,DECISIONS,LOCAL,M2,M3,TESTS}.md.

### Scope and limits

- Fictional credentials, synthetic pins and service schedules, manually entered quotes, assigned sites, prepaid only and a maximum 25 recent records per desk. No road ETA or live inventory. Use Refresh to recheck replies. No externally delivered alerts. No buyer booking history exists at this stage.
- The optional calendar reminder downloads a file on the buyer’s device. Fee liability and actual approval are outside this milestone. Incomplete cross-milestone requirements stay open in requirements.csv. The public website, imagery, scroll behaviour, Double L and existing offline preview are unchanged.
- Applied python -m alembic upgrade head and python -m app.seed twice on native PostgreSQL with DB_PORT=55433. Each seed reported 8 organisations, 13 memberships, 9 sites and 22 zones. The signed hotel terms are fictional seed data.

### Verification

- From apps/api ran python -m ruff check . and python -m pytest -q -p no:cacheprovider --tb=short. All 45 tests passed, including 10 procurement tests. Repeated the 10 separately after fixing the test selectors for multiple records sharing the frozen timestamp. The new modules, migration and procurement tests pass Ruff formatting. A wider optional format check also reported existing style differences outside the new modules. No blanket reformat was applied.
- From the root ran npm.cmd run schema, schema:check, lint, typecheck, test:web and build. All passed, including the three component tests. Also ran node --check tools/test_procurement.mjs and the kit and brand checks.
- With the isolated server and PLAYWRIGHT_CHANNEL=chrome, ran node tools/test_procurement.mjs. The first shortlist query hit a database timeout during a cold start. A retry passed in four independent sessions with 360 and 1440 CSS pixel views. Inspected the comparison and supplier screenshots under .local/qa/m3. The 600 L hybrid result matched fixtures/hotel.json. Tide House at ₦766,000 undercut Palm Quay by ₦5,000. Palm Yard missed the deadline.
- Stopped the rehearsal API and restored the ordinary API. A fresh read-only lane query took under a second on both databases. Each returned 14 lanes and zero requests and offers. The startup timeout may recur on a slow machine. If a shortlist fails, reopen the saved draft and review again. No invitation is sent by discovery.
- Ran node tools/check_stack.mjs connected. Both widths showed API available and database ready.
- All ten Chrome regression cases passed across runs. The initial npm.cmd run test:e2e passed the six public cases. The workspace assertion now checks the global simulation label and the extra panel label independently. Ran npm.cmd run test:e2e -- workspace.spec.ts and reran its mobile operations case with --project=mobile --grep Operations after a local connection timeout at sign-out. Repeated lint and TypeScript after the selector update. Browser checks used Chrome emulation. Physical devices and other engines remain unverified.

## 15 December 2026 · M4 approval through delivery

Use [the delivery rehearsal](docs/M4.md). The 600 L Harbour Hotel example retains the M3 comparison, then separates buyer approval, supplier confirmation, the transfer report, finance acknowledgement, supplier updates and authenticated receipt. The restricted annex retains its exclusive contract. M5 has not started.

### Files changed

- API under apps/api/app — bookings.py, domain/delivery.py, domain/procurement.py, identity.py, procurement.py, workspace.py, seed.py and seed_access.py. Migration apps/api/migrations/versions/0009_delivery.py.
- Contracts and web — contracts/openapi.json, apps/web/lib/api.d.ts, apps/web/app/api/v1/access/[...route]/route.ts, apps/web/components/{jobs.tsx,jobs.css,workspace.tsx,procurement.tsx}.
- Tests — apps/api/tests/{test_access.py,test_bookings.py,test_foundation.py} and tools/test_procurement.mjs.
- Handoff — README.md, STATUS.md, requirements.csv and docs/{API,DECISIONS,LOCAL,M3,M4,TESTS}.md.

### Boundaries

All bookings, account aliases, tickets, crews and payment references are simulated. Payees are immutable review records. Dispatchers record actions for their own suppliers. There is no driver login, live payment, platform dispatch, refund, document upload or external message. Desk reads process local timers. The demo flags unanswered receipts and payment reports after 15 minutes. Case resolution, fee posting and financial adjustments remain outside M4. Chrome viewport checks cannot establish support on physical devices or other engines. The public site and offline preview were unchanged.

### Local checks

- Kept PostgreSQL 17 and PostGIS on port 55433. Used Node 24.13.0, npm 11.6.2 and Python 3.12.14. Ran python -m alembic upgrade head on the ordinary simulation and repeated python -m app.seed. Both runs reported 8 organisations, 16 accounts and memberships, 9 sites and 22 zones.
- The M4 API tests include a distinct approval key per competing transaction, a command replay, five-minute cutoff, a replacement at a changed price, payee suspension, duplicate transfer protection, missed dispatch with a contested payment, silence, a full receipt and a 30 L shortfall. The parallel test uses isolated table copies in the marked test database without extending database creation rights.

### M4 verification

- Ran python -m ruff check . and python -m pytest -q -p no:cacheprovider --tb=short from apps/api. The first full run had one sign-in audit timeout. Matched the isolated HTTP test fixture’s statement timeout to the 12-second rollback server allowance without changing the normal API setting. All 53 tests passed on rerun. After aligning challenge and session issuance with the database clock used to check expiry, reran the 14 access and booking tests successfully. The isolated race test uses writable table copies because the test migration role cannot create a new schema.
- Ran npm.cmd run schema, schema:check, lint, typecheck, test:web and build. All passed, including three component checks. Chrome exposed a site-switching bug caused by shared React keys. Separated those keys, asserted a single active panel, rebuilt the production app and rechecked lint and node --check tools/test_procurement.mjs.
- With PLAYWRIGHT_CHANNEL=chrome and the isolated rollback server, ran node tools/test_procurement.mjs --delivery. The six-account run passed. Reviewed 1440 and 360 CSS pixel captures under .local/qa/m4. The buyer saw the cleared ₦766,000 transfer. The recipient saw the ticket and discrepancy without bank details or prices. The 570 L acceptance opened a 30 L case and froze fees. After stopping the rollback API and restoring the regular service, read-only checks found zero requests, offers, bookings, transfer references and cases in both demo and test databases.

- On the ordinary stack, node tools/check_stack.mjs connected and npm.cmd run test:e2e passed with PLAYWRIGHT_CHANNEL=chrome. All ten mobile and desktop cases passed in the same run. python -X utf8 tools/verify_kit.py and python -X utf8 tools/verify_brand.py passed. See [Windows restart and stop instructions](docs/LOCAL.md). No deployment, real transactions, outbound messages or commits.

## 15 December 2026 · M5 finance, evidence and reporting

See [the reconciliation rehearsal](docs/M5.md) for the accounts and expected balances. Local simulation only. M6 has not started.

### Files changed for M5

- API in apps/api/app — finance.py, domain/finance.py, bookings.py, relationships.py and workspace.py. Migration apps/api/migrations/versions/0010_finance.py. Tests apps/api/tests/test_finance.py and apps/api/tests/test_foundation.py.
- API contract and web — contracts/openapi.json, apps/web/lib/api.d.ts, apps/web/app/api/v1/access/[...route]/route.ts, apps/web/components/finance.tsx, finance.css, procurement.tsx and workspace.tsx. Browser walkthrough tools/test_finance.mjs.
- Handoff — README.md, STATUS.md, requirements.csv and docs/{API,DECISIONS,LOCAL,M4,M5,TESTS}.md. No marketing or brand changes.

### Scope and limits

The local invoice fixture follows ₦1m to ₦400k outstanding after allocation, then ₦300k collectible during a ₦100k dispute. The credit note requires separate buyer and finance acceptances plus reviewer closure. The final ₦300k allocation leaves zero. The hotel rehearsal applies the separate 30 L correction at ₦1,270/L, producing ₦38,100 for direct resolution. See the invoice history for the original, acknowledgements and closure.

D01, F01–03 and R01 have API evidence. D02 remains bounded by zero-fee awards with read-only positive examples. D03 uses in-app events and refresh. F04 uses active terms and signed-in buyer reminders only. R02 supports scheduling and starting a fresh local draft, without forecasts. Evidence is limited to synthetic snapshots. No external messages, live services, recovery, supplier credit, automatic refunds or quality certifications.

### Verification

- Applied python -m alembic upgrade head on the existing local PostgreSQL 17 database at port 55433. Verified 0010_finance at head. Two seeds returned the same 8 organisations, 16 users, 16 memberships, 9 sites, 22 zones, 4 demo suppliers and 14 rules.
- In apps/api, python -m ruff check . and python -m pytest -q -p no:cacheprovider --tb=short passed. All 58 tests passed including the five M5 tests with ledger and fee fixtures. Coverage includes duplicate and stale commands, scope denials, a split allocation and reversal, the quantity case and a later quality escalation. The reviewer scorecard includes aggregate totals without returning non-case invoice details.

- Ran npm.cmd run schema, schema:check, lint, typecheck, test:web and build. Contract and generated types matched. All three web tests and the production build passed. Fixed the initial unused import and hook dependency diagnostics. node --check tools/test_finance.mjs also passed.
- With PLAYWRIGHT_CHANNEL=chrome, ran node tools/test_finance.mjs on the rollback-only API. The three signed-in profiles completed import, evidence viewing, verification, reporting, allocation, dispute, agreement, closure and CSV download. The browser checked the redacted row for ₦300,000 remaining. The API fixture also covers the final payment. Reviewed desktop, mobile and scorecard captures in .local/qa/m5 at 1440, 360 and 1200 CSS pixels. No horizontal overflow. These are Chrome emulations. Other engines and real devices remain untested.
- Stopped the rehearsal and restored the regular API. The initial connection check timed out and readiness returned 503. Retried the read-only rollback check with a 30-second connection allowance. Both databases had 14 lanes and zero requests, offers, bookings, transfer references, delivery cases, bills, invoice transfers, allocations, review files and subscription trials. The application timeout is unchanged. The website, workspace and readiness probe returned HTTP 200. Slow initial database connections can still require a refresh.
- python -X utf8 tools/verify_kit.py and python -X utf8 tools/verify_brand.py passed. No deployment, live transaction, real document processing or commit. Stop and restart using [the native Windows instructions](docs/LOCAL.md).
- On the restored regular stack, node tools/check_stack.mjs connected passed at both widths and npm.cmd run test:e2e passed all 10 Chrome regressions in one run. Rehearsal notes are in [M5](docs/M5.md). M6 requires separate instruction.
