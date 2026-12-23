# Engineering handoff

**Current stage** - [ENT2 operating controls](docs/ENT2.md) in local simulation following [ENT1 finance and portfolio controls](docs/ENT1.md). Formal approval remains open. Enterprise v2.1 and PRD v0.23. See the [pricing walkthrough and file list](docs/PRICING_UPGRADE.md). [M8 local rehearsal](docs/M8.md) is in acceptance testing. See [M7 acceptance evidence](#m7-acceptance-update--21-december-2026) and [review instructions](docs/M7.md). See [service navigation and tests](#17-december-2026--v192-service-navigation). See [website upgrade and validation](docs/UPGRADE_1_9_1.md) and [previous reconciliation](docs/UPGRADE_1_7.md). SITE and M0 now include the Lagos State coverage simulation. See the [geography change list](docs/GEOGRAPHY_CHANGES.md) and [coverage guide](docs/COVERAGE.md). See [Windows startup and checks](docs/LOCAL.md).

**Next application task** - Review the [ENT2 simulation](docs/ENT2.md) and [ENT1 evidence and remaining approval gates](#22-december-2026--ent1-joint-purchases-and-acceptance-rehearsal). Keep ENT3 gated. The [pre-M7 diesel checks](docs/DIESEL_CONTROLS.md) passed in simulation. Review [M8 evidence and remaining gates](docs/M8.md). Physical Android and iPhone acceptance is deferred to pre-launch. W01–03 and LEPW03 remain mandatory before any external pilot. See [M6](docs/M6.md). See [M5](docs/M5.md). See [M4](docs/M4.md). See the [M3 hotel rehearsal](docs/M3.md). See the [M2 rehearsal](docs/M2.md). M1 walkthrough and fictional accounts are in [Access rehearsal](docs/M1.md).

Milestone results below describe the scope at the time of each rehearsal. The 20 additional v1.7 rows assigned to M1–M5 have been reviewed. All 20 now have local simulation evidence. See the 17 December closeout below. The [tracker](requirements.csv) records individual results.

| Work | State | Evidence |
| --- | --- | --- |
| SITE | Verified locally | Static build, [browser checks](website/qa/CHECKS.md) and offline preview |
| M0 | Verified locally on PostgreSQL 17 and PostGIS | RG01, migration, seed, service tests and two-width outage drills below |
| M1 | Verified locally | B01, S01, ZN01, RG02 and RG03. See the M1 handoff below. |
| M2 | Implemented locally | Private invitation and agreement rehearsal. See boundaries below. |
| M3 | Implemented locally | Private quotes through approval preview. See the M3 handoff below. |
| M4 | Implemented locally | Simulated bookings, payment acknowledgements, delivery and discrepancy capture. |
| M5 | Implemented locally | Simulated invoices, evidence, reconciliation, cases and reporting. See the M5 handoff below. |
| M6 | Implemented locally | Ask LitravaEnergies, scoped evidence, unsent drafts and simulated support. See [the rehearsal](docs/M6.md). |
| M7 | Implemented locally, physical acceptance deferred to pre-launch | Chrome, Edge, WebKit, offline revocation, safe updates and 200 measured screen refreshes. See [remaining checks](docs/M7.md#real-device-sign-off). |
| M8 | Local rehearsal · acceptance open | [Zone controls and remaining gates](docs/M8.md) |
| M9 | Planned | Founder acceptance remains gated |
| ENT1 | Local engineering rehearsal passed | [Close, allocations, subscription reporting and offboarding](docs/ENT1.md). Formal acceptance still gated. |
| ENT2 | Local simulation · formal acceptance open | [Tank balances, generator performance, existing cards and board reports](docs/ENT2.md) |
| ENT3 | Deferred | See [Enterprise roadmap](BUILD_PLAN.md) |
| A1, A2, A3, F1, F2, F3, G1, E1–2, GAS0–4, AB0–2 | Deferred | Require a separate product decision |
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

## 16 December 2026 · M6 Ask LitravaEnergies

The walkthrough is in [M6](docs/M6.md). Use [the Windows setup](docs/LOCAL.md) and [the workspace](http://127.0.0.1:3000/workspace). Request a local code for 00000000004, use Open local inbox and verify. At Cedar Home choose Ask LitravaEnergies. Try “Who can deliver 600 L every Friday?” and supply the missing terms. Change the volume, inspect the unsent draft, return to history and try a support handoff.

### Scope and evidence

- Reviewed the existing M0–M5 stack, the additional v1.7 pack, Abuja prompts, 90-day plan and industry review. Adopted EN04 and docs/ENTERPRISE.md for this milestone. No change to launch scope. See [decisions](docs/DECISIONS.md).
- The API uses apps/api/app/assistant.py, app/domain/assistant.py, app/workspace.py and migrations/versions/0011_assistant.py. Reuses the signed-in actor, site grants, discovery shortlist, quote comparison, bookings, finance statements and versioned command receipts. The local adapter supplies typed intents. Server code retrieves and formats the permitted evidence. Support is a separate explicit action.
- Next.js uses apps/web/components/assistant.tsx and assistant.css, workspace, procurement, jobs, finance and relationships components, the access proxy and generated types in apps/web/lib/api.d.ts and contracts/openapi.json. The original Double L artwork and brand assets are unchanged.
- AI01–06, T05, CH01–08, CT01–08 and EN04 have local simulation evidence in requirements.csv, apps/api/tests/test_assistant.py and tools/test_assistant.mjs. CH09 remains in progress for an approved production retention and deletion policy. Local history stores normalised summaries and reconstructs answers under current grants. The demo stores reviewed support notes and references. Keep all entries fictional.
- The 73 labelled cases in fixtures/assistant_requests.json exercise extraction against expected fields. This is a deterministic regression suite. It does not measure accuracy on unseen conversation. The startup gate disables interpretation on fixture failure. No external AI, private research contacts, direct supplier outreach, payment, new quote or approval from chat.

### Verification

- Ran python -m alembic upgrade head on the local PostgreSQL and PostGIS stack at port 55433. python -m alembic current reports 0011_assistant at head. The local installation and Docker configuration remain separate.
- From apps/api with DB_PORT=55433, python -m ruff check . and python -m pytest -q -p no:cacheprovider --tb=short passed. Final run 138 passed including 80 assistant checks. All 73 labelled cases matched the expected fields. Integration tests include a ₦766,000 versus ₦771,000 comparison, an earlier deadline, expiry, a 30 L shortfall, a ₦600,000 reported transfer, credit refusal, reconciled balances, scoped spending, revoked membership, rival bid denial, quality routing, staff permissions and site exclusivity. No unexpected writes or disclosures in those tests.
- npm.cmd run schema, schema:check, lint, typecheck, test:web and build passed. Generated OpenAPI and web types match. All three web unit tests passed. Corrected lint findings in the assistant test and CSS. node --check tools/test_assistant.mjs and git diff --check passed.
- With PLAYWRIGHT_CHANNEL=chrome, node tools/test_assistant.mjs passed on the isolated rollback API. Chrome 158.0.8127.38 used three profiles, 360 and 390 px mobile, 768 px tablet, 1024 and 1440 px larger windows, reduced motion and local networking. Checked keyboard launch, focus restoration, named controls, touch heights, horizontal overflow, a 200% root font-size setting and page errors. Reviewed screenshots under .local/qa/m6. Fixed low-contrast welcome text and checked the revised heading. Verified private history, an unsent 500 L draft, supplier privacy, case preview, recovery from a lost response with one case, staff reply, resolution and reopening.
- Stopped the isolated server and restored the regular API. Read-only counts in litrava_demo and litrava_test showed 14 lanes each and zero requests, private offers, bookings, transfer references, delivery cases, invoices, transfers, applications, evidence files, trials, conversation threads and help cases. node tools/check_stack.mjs connected passed at 360 and 1440 px. Website, workspace and API readiness returned HTTP 200.
- npm.cmd run test:e2e passed all 10 existing Chrome tests on the regular stack, five mobile and five desktop.
- python -X utf8 tools/verify_kit.py and python -X utf8 tools/verify_brand.py passed with 209 mapped requirements. Brand checks cover Double L logos, fonts, icons and the website aliases.

### Limits and next task

- Local, fictional data only. The assistant recognises supported phrases. Unknowns need clarification or the existing forms. A refill reminder requires manual setup. No recurring purchases. Spending covers the authorised site or account and available evidence. It cannot fill gaps in a multi-site audit. Staff review is simulated with manual refresh. Independent quality assessment, production deletion rules, live service hours and regulatory approvals remain outstanding.
- Emulated Chrome coverage only. Physical hardware, assistive technology, other engines, native zoom, the throttled 100-load study and the full matrix on every device remain untested. No release decision, external integrations, deployment or live transactions.
- Stop after M6. The next application task would be M7 PWA reliability under a separate instruction.

## 16 December 2026 · Project 1.7 documentation and preview

Merged the [supplied upgrade](ABUJA_BUILD_PROMPTS.md) by requirement ID. See [all 31 added and 38 updated files](docs/UPGRADE_1_7.md). The prior working tree, including uncommitted M6 work, was the comparison baseline. All 209 earlier tracker records match the baseline, including 87 statuses that differed from the starter package. Added 59 rows. EN04 retains its test reference. No duplicate IDs or milestone conflicts. The new rows comprise 21 planned and 38 deferred. No new application requirements marked verified.

- Ran python tools/sync_skill.py, python -X utf8 tools/verify_kit.py and python -X utf8 tools/verify_brand.py. Both skill copies match. Kit checks cover all 48 sections, 268 IDs, Lagos configuration and the enterprise, LPG and Abuja synthetic suites. No real study observations or decisions were recorded.
- Rebuilt with python website/tools/portable.py and python tools/build_site.py. Windows denied the first sandbox temporary directory. Retried the local build with normal Windows permissions. All five python tools/test_site.py checks passed, including exclusion of the study, internal fixtures and customer PDF from the preview. The build contains 24 public files.
- node --check passed for website/demo.js, website/story.js and tools/test_preview.mjs. Ran node tools/test_preview.mjs against the refreshed local preview and the offline export. All 11 Chrome layouts and three offline demo widths passed. See [website evidence](website/qa/CHECKS.md).
- Ran python -m pytest -q -p no:cacheprovider --tb=short from apps/api with DB_PORT=55433. All 138 tests passed, including diesel, private relationships, approvals, reconciliation and assistant permissions. File hashes confirm unchanged application, migrations, contracts, chapter controls and video. Website, workspace and readiness probe returned HTTP 200.
- The project documentation, research templates and marketing examples are synchronised. Device testing, screen readers, printing, real field research and commercial approvals remain open. No commit, external outreach, service activation or deployment. The subsequent review of all 20 additional M1–M5 rows is linked above. M7, enterprise and research milestones remain unstarted.

## 16 December 2026 · Review of diesel controls before M7

Reviewed all 20 additional M1–M5 requirements from project 1.7. See [the walkthrough and evidence map](docs/DIESEL_CONTROLS.md) and [individual test references](requirements.csv). No M7 work, external AI, messaging, deployment or live orders.

- Applied migration 0012_controls on the local PostGIS database at port 55433. Two seed runs produced the same 8 organisations, 17 users and memberships, 9 sites and 22 zones. The hotel requester is 00000000017. The director is 00000000013.
- Added effective grant checks, invitation source records, versioned commercial fields, sealed opening and a monthly commitment check. Private management records require deliberate sharing and buyer confirmation. Added independent receipt evidence, scoped adjustments, digest decisions and a permission-filtered evidence export. The assistant honours current grants and the sealed comparison.
- Ran npm.cmd run build, npm.cmd run schema:check, npm.cmd run typecheck, npm.cmd run lint, npm.cmd run test:web (3 passes), Ruff and the project and brand checks. The API and TypeScript contracts match.
- Chrome with the rollback-only server passed node tools/test_procurement.mjs --delivery. Three private offers, a separate approver, quote expiry after the reply deadline, 600 L ordered, 570 L received and a restricted 30 L case passed at desktop and mobile widths. node tools/test_finance.mjs passed the bilateral statement, agreed credit, separate decision records, redacted CSV and JSON evidence pack with ₦300,000 outstanding.

## 17 December 2026 · v1.9.1 website and planning update

SITE now includes a four-sector scroll, shared Gas menu, guided fictional examples, public Ask Litrava prompts and a registration-free calculator. Commercial Gas, introductions, lead capture and revenue collection remain disabled. The Lagos State prepaid diesel pilot remains first, followed by the proposed bulk LPG study. Abuja discovery is independent.

All 268 previous tracker rows were retained verbatim. GS17–GS28 bring the total to 280. GS01–GS28 remain deferred to GAS0–GAS4. Website examples do not verify application requirements. No M0–M6 status changed. The [v1.9.1 report](docs/UPGRADE_1_9_1.md) records new checks separately from prior milestone evidence.

Verification on 17 December passed the kit and brand checks, static build and five packaging tests, the Gas calculator and role checks, seven Gas browser sizes, eleven layout sizes, offline examples, lint, type checks, schema comparison, web build, three unit tests and ten application browser tests. The API run passed 142 of 148 initially. All six failures passed in a separate eight-test retry on the local database. See [the full results and screenshots](docs/UPGRADE_1_9_1.md).

## 17 December 2026 · v1.9.2 service navigation

The six service groups now use a [shared catalogue](website/services.js) on desktop and mobile. The [approved brief](SERVICE_MENUS_PROMPT.md) and [service matrix](docs/SERVICES.md#service-navigation-in-v192) describe the 23 informational entries, 13 fictional examples and one calculator. The buyer invitation shows independent confirmation of sites and existing agreements. No messages, account changes, trading or paid services are enabled.

- Open [the site](http://127.0.0.1:4500/) using `python tools/preview_site.py` or double-click [the portable file](website/LitravaEnergies_Preview.html). Try [Fleet on desktop](docs/website-review/v192-1440-fleet.png), [Aviation on mobile](docs/website-review/v192-390-aviation.png) and [the supplier menu](docs/website-review/v192-390-suppliers.png).
- `python website/tools/portable.py`, `python tools/build_site.py` and `python tools/test_site.py` rebuilt the offline HTML, packaged 28 files and passed five tests. Hashes matched all six updated public sources in the build.
- `node tools/verify_service_menus.cjs` and `node tools/verify_gas_site.cjs` passed. Checked the exact labels and order from the brief, all 35 templates, 20 guided answers and local assets. `python tools/verify_kit.py`, `python tools/verify_brand.py`, `npm run lint` and Node syntax checks passed.
- `node tools/test_service_menus.mjs` passed in local Chrome at 320 × 568, 390 × 844, 568 × 320, 820 × 1180, 1051 × 560, 1161 × 720, 1280 × 800, 1366 × 440 and 1440 × 900. All six menus passed keyboard, focus and layout checks. Both 390 and 1440 exercised all 14 destinations. An initial browser timeout was retried. The wide, short landscape case uses the existing compact menu below 551 px in height.
- `node tools/test_gas_site.mjs` passed at seven sizes. `node tools/test_preview.mjs` passed eleven layout checks, reverse scrolling, static and missing-film fallback, and offline examples at 1366, 390 and 320. The older test now selects the visible Diesel chapter button independently of the matching menu shortcut.

No changes to application milestones, database, contracts, authentication or tracker evidence. SHA-256 comparison verified 95 protected files against the pre-upgrade working tree. Browser checks used simulated sizes in Chrome. Physical devices and other engines were not tested. Application suites were not repeated for this marketing-only change. The remaining pre-M7 diesel review is unchanged.

### v1.9.2 file list

**Modified (18)**

- `README.md`
- `STATUS.md`
- `docs/DECISIONS.md`
- `docs/EXPERIENCE.md`
- `docs/SERVICES.md`
- `tools/build_site.py`
- `tools/test_gas_site.mjs`
- `tools/test_preview.mjs`
- `tools/test_site.py`
- `tools/verify_gas_site.cjs`
- `website/LitravaEnergies_Preview.html`
- `website/README.md`
- `website/demo.js`
- `website/gas.js`
- `website/index.html`
- `website/qa/CHECKS.md`
- `website/story.js`
- `website/style.css`

**Created (7)**

- `SERVICE_MENUS_PROMPT.md`
- `docs/website-review/v192-1440-fleet.png`
- `docs/website-review/v192-390-aviation.png`
- `docs/website-review/v192-390-suppliers.png`
- `tools/test_service_menus.mjs`
- `tools/verify_service_menus.cjs`
- `website/services.js`

## 17 December 2026 · Diesel control review completed before M7

All 20 additional v1.7 requirements assigned to M1–M5 have local simulation evidence. The [walkthrough](docs/DIESEL_CONTROLS.md) covers the five rows that were previously partial. The [tracker](requirements.csv) lists checks for each requirement.

- **EN01** separates asset and cost centre access at the same physical location. The Harbour Hotel and Laundry tank examples have independent grants.
- **PN04** keeps the original introduction and records the operations review separately. Disputed attribution pauses fees.
- **PN08** lets a trial participant return to free participation without losing access to evidence or statements.
- **AU02** records each delivery against its own ticket and receipt. The 600 L rehearsal accepted 300 L and 270 L, rejected 30 L and opened a single discrepancy with the fee frozen.
- **AU06** requires separate buyer approval to reverse a receipt allocation. The proposal leaves balances unchanged until approval.

### Local verification

- Applied additive migration `0013_diesel_review` on local PostgreSQL/PostGIS port 55433. Ran `python -m alembic upgrade head`, `python -m alembic current` and `python -m app.seed`. The seed has 8 organisations, 17 users, 10 site and asset partitions and 22 zones.
- API lint passed with `python -m ruff check .`. The full suite passed with `python -m pytest -q -p no:cacheprovider --tb=line` (154 tests).
- Ran npm scripts `schema`, `schema:check`, `lint`, `typecheck`, `test:web` (3 passed) and `build` successfully.
- Chrome rehearsals passed at 360 and 1440 px with `node tools/test_finance.mjs --controls` and `node tools/test_procurement.mjs --delivery --split`. These used the rollback-only test database.
- `node tools/check_stack.mjs connected` passed on both widths. `npm.cmd run test:e2e` passed all 10 Playwright checks, including session isolation, site selection, operations MFA, outage recovery and coverage.

These results cover Chrome in simulated mobile and desktop viewports. Physical devices and other engines remain unverified. No live fees, funds, external communications or deployment were enabled. M7 offline reliability and the later enterprise stages remain separate work.

## 21 December 2026 · Enterprise v2.0 and M7

The founder reported M6 complete. Regression evidence below independently covers the local M0–M6 simulation. Prior dated entries describe earlier builds. The current authority is [PRD v0.22](PRD.md) with 48 sections, 280 existing IDs and 26 new IDs merged without collision. [Tracker](requirements.csv) has 306 rows. The new policy supersedes previous supplier fee and ranking assumptions across every sector. Historical quotations, records, older document editions and prior test results remain available for context.

### What changed

- [Commercial policy](docs/COMMERCIAL_MODEL.md) and [entitlements](docs/M7.md) make participation free for all suppliers and basic buyers. Keep independent delivery charges, fuel invoices, negotiated credit, private agreements, eligibility and mutual invitations. Buyers pay suppliers directly. Optional buyer software, training and integration work remain separate. No commission, payment provider, real subscription income, dispatch or credit service was activated.
- Migration 0014_buyer_plans follows 0013_diesel_review. The read-only report before and after migration found zero historical matching entries, positive flags, affected suppliers and archived trials. The legacy insert privilege changed from true to false. There was no scheduled fee job. No historical rewrite or refund. The downgrade preserves evidence and the write prohibition. No downgrade was run against the working database.
- Compatibility changes are deliberate. Old fee responses are zero, stale fee approvals cannot enable billing, and subscription requests containing a client amount fail validation. Buyer administration, account scope, membership, active site, version and expiry gate the trial. An optional workspace choice supports authorised dual membership. No existing account is auto-enrolled.
- [Website review](website/qa/CHECKS.md) includes phone and desktop screenshots. The home page leads with cost control, links to the private estimate and Enterprise, and retains the four cinematic chapters, six menus and diesel quote access. Public pricing remains absent. [Savings](docs/SAVINGS.md) distinguishes estimates, flags, independently validated effects and realised net benefits. The signed finance register is deferred.
- [Walkthrough](docs/M7.md) covers install guidance, the public offline shell, encrypted opt-in tab drafts, simulated alerts, revalidation, retry and safe worker refresh. [Windows startup](docs/LOCAL.md) uses PostgreSQL on 55433. Open http://127.0.0.1:4500/ to estimate savings. Open http://127.0.0.1:3000/workspace and use 00000000001 for drafts or 00000000013 for Reports. Request a code and read the simulated inbox. Use only synthetic information.

### Local results

Run from the repository root unless specified. For browser tests set PLAYWRIGHT_CHANNEL=chrome. Run the rollback groups one at a time, restarting the isolated test server per group as described in [tests](docs/TESTS.md). Never mix pytest and the rollback server.

| Checks executed | Observed result |
| --- | --- |
| `python -X utf8 .local/LitravaEnergies_Enterprise_v2_0/tools/check.py .` and `node .local/LitravaEnergies_Enterprise_v2_0/tools/verify.cjs` | Reference checks passed. Reviewed scanner matches including legitimate delivery amounts, explicit fee prohibitions, history and compatibility fields. The reference folder is local input only. |
| `python tools/sync_skill.py`, `python -X utf8 tools/verify_kit.py`, `python -X utf8 tools/verify_brand.py` | Synced skill, tracker, links, sector fixtures, logo, icons and contrast checks passed. |
| `python -X utf8 website/tools/portable.py`, `python tools/build_site.py`, `python tools/test_site.py` | Portable preview regenerated, local website build and 5 tests passed. |
| `node tools/verify_savings.cjs`, `node tools/verify_service_menus.cjs`, `node tools/verify_gas_site.cjs` | Passed arithmetic and scenario checks. Six menus, 14 preview/calculator actions and 23 inactive entries. |
| `node tools/test_preview.mjs`, `node tools/test_gas_site.mjs`, `node tools/test_service_menus.mjs`, `node tools/test_savings.mjs` | Passed 11 preview sizes plus three portable checks, seven Gas, nine menu and seven estimator sizes. Includes reverse scroll, reduced motion, keyboard, focus, private inputs, clear/reset, zero, invalid, large and negative values. ₦100m at 2% with ₦250k monthly software gave ₦2m gross, ₦1.75m monthly net and 0.25% break-even. |
| In apps/api with DB_PORT=55433 and .venv, `python -m app.commercial`, `python -m alembic upgrade head`, `python -m ruff check .`, `python -m pytest -q -p no:cacheprovider --tb=line` | Migration and lint passed. 160 tests passed, including PostGIS, permissions, free trading, grants, expiry, dual workspace, terms, booking, 600/570 L dispute, finance and assistant scope. |
| `npm.cmd run schema`, `npm.cmd run lint`, `npm.cmd run typecheck`, `npm.cmd run test:web`, `npm.cmd run schema:check`, `npm.cmd run build` | All passed including 3 unit tests and the Next production build. |
| `npm.cmd run test:e2e` | 10 passed on the isolated rerun. The earlier concurrent run had three timeouts. |
| `node tools/test_pwa.mjs` | Chrome 158 and Edge 159 each passed 360 and 1440 px. Tested storage denial, consent, draft recovery, offline reload, no queued writes, alert fallback, install dismissal, stale worker, missing acknowledgement lookup, site switch and sign-out. |
| `node tools/test_buyer_plan.mjs` | Two competing grant requests returned 200 and 412. Two retries of the accepted key preserved one effect. Stale version and downgraded report denied. Free history retained. The rollback harness serialises database work. |
| `node tools/test_relationships.mjs` | Passed private invitation, invoice privacy, selective sharing, dispute, bilateral confirmation, exclusivity, amendment, Net 30 denial, scoped export and history retention. |
| `node tools/test_procurement.mjs --delivery --split` | Three private bids, booking, separate roles, two receipts totalling 570 of 600 L, a 30 L case and zero supplier charge passed. |
| `node tools/test_finance.mjs --controls`, `node tools/test_assistant.mjs` | Finance, credit, disputes, export and control checks passed. M6 scoped chat, drafts, support, keyboard, mobile, tablet, desktop and 200% zoom passed. |
| `python tools/enterprise_documents.py` with python-docx and `node tools/print_enterprise.mjs` | Editable PRD (internal copy), 62-page PDF (internal copy) and [one-page profile](customer/Profile_v5.pdf) regenerated. Extracted all 306 IDs from both PRD formats. PDFs use a separate browser print rendering. Native Word pagination was not verified. |

### Release boundary

M7 local implementation and browser simulation are in place. Keep device acceptance open for Android installation, iPhone Safari/Home Screen, native screen-reader and touch review, supported HTTPS update behaviour and shared-device testing. Browser emulation does not establish those results. Push, SMS and email remain simulated. Pending retry keys are in memory only. No independent database stress run. The T01 95-of-100 low-bandwidth gate belongs to M8.

M7 device acceptance and local M8 engineering can now proceed in parallel by founder decision. Keep M9 gated. After a separate decision, ENT1 covers a signed monthly finance close with existing suppliers, ENT2 adds consumption, tank and fleet checks and board reporting, and ENT3 adds scoped ERP, sensor, SSO and group integration. See [dependencies](BUILD_PLAN.md) and [acceptance](docs/ACCEPTANCE.md). No future sector, commercial operation or live integration has been enabled. No deployment, commit or push.

### Source export

The local handoff is LitravaEnergies_Project_v2_0.zip beside the repository. A clean export rehearsal verified 350 files, CRC, per-file SHA-256 and the kit, brand, estimator, menus and Gas checks from the extracted copy. The export includes source, lockfiles, templates, brand, tests, editable documents, PDFs and the portable site. Keep earlier document editions for historical context only. It omits the upgrade input, credentials, .env files, database contents, logs, uploads, build outputs, dependency directories, VCS history and archives. The blank template is local.defaults. Run `python tools/setup_local.py` to generate fresh local secrets. Keep this internal project package private.

## 21 December 2026 · Buyer messaging review

Updated the hero, metadata, Enterprise preview, Get Started, FAQs, guided supplier answer and buyer welcome to explain keeping trusted suppliers and discovering new ones. Aligned the PRD, website guide, Enterprise and onboarding notes and customer profile. Regenerated the portable site and active Word and PDF documents. No change to trading behaviour, eligibility, milestones or the pending M7 device review.

Passed `python website/tools/portable.py`, `python tools/build_site.py`, `python tools/test_site.py` (5), `node tools/verify_savings.cjs`, `node tools/verify_service_menus.cjs`, `node tools/test_savings.mjs` (7 sizes with exact copy and clearance checks) and `node tools/test_preview.mjs` (11 sizes and 3 portable checks). npm scripts lint, typecheck, test:web (3) and build passed. [Phone](docs/website-review/v20-390-home.png), [tablet](docs/website-review/v20-820-home.png) and [desktop](docs/website-review/v20-1440-home.png) show Chrome viewports. No physical device tests in this copy review.

## M7 acceptance update · 21 December 2026

M7 installation and reliability controls are implemented in the local simulation. W04–W10 and LEPW01–02 have local browser evidence. W01–03 and LEPW03 still need device sign-off. No physical mobile device was available. At this M7 checkpoint M8 had not yet started. See the subsequent M8 entry below. No migrations, authentication, billing, commercial or release settings changed.

### Changes

- apps/web/components/reliability.tsx and reliability.css show installation options after authentication, suppress them in standalone mode, support returning to dismissed guidance, restore keyboard focus, enlarge the consent target and keep pending edits safe. An update is blocked during an approval, open task, unconfirmed command or unsaved diesel draft, including after closing its panel.
- apps/web/components/workspace.tsx restores sign-in after reconnect, resets the authorised subtree with the session/site scope and clears stale draft data after failed authorisation. Procurement marks open edits and approval previews as unsaved. The Apple touch icon reuses approved artwork.
- The test harness uses synthetic memberships, the isolated rollback server, real browser engines, a temporary loopback TLS origin and browser network emulation. No push subscription, message or transaction leaves this machine.

### Evidence

| Command | Result |
| --- | --- |
| `npm.cmd run lint`, `npm.cmd run typecheck`, `npm.cmd run schema:check`, `npm.cmd run test:web`, `npm.cmd run build` | Passed. Three unit tests passed. Merged duplicate CSS selector after a style warning and reran lint cleanly. |
| `npm.cmd run test:e2e` | All 10 existing mobile and desktop checks passed on the restored local simulation. Coverage preview, workspace and ready endpoint each returned HTTP 200. |
| `node tools/test_pwa.mjs` with PLAYWRIGHT_CHANNEL=chrome and msedge | Chrome 158.0.8127.38 and Edge 159.0.4402.72 passed at 360×850 and 1440×850. Six public cache entries only. Offline drafts, denied storage, no queued writes, staged worker, blocked update, confirmed reload with 726 L restored, lost-response status lookup, site switch and logout passed. |
| `node tools/test_m7_devices.mjs` | Chrome with Pixel 5 emulation passed HTTPS manifest and sign-in, signed-out reconnect, keyboard and accessible names, 44 px control heights, 200% root text, simulated cancellation, SMS fallback, opt-out and removal of a requester’s access while offline. Draft cleared on reconnect, relaunch required sign-in. |
| `$env:WEBKIT_PATH="$env:LOCALAPPDATA\ms-playwright\webkit-2359\Playwright.exe"` followed by `node tools/test_m7_devices.mjs --webkit` | WebKit 27.2 with iPhone 13 emulation passed Safari guidance, dismissal and return, standalone suppression, accessibility, fallback, discard, simulated offline revocation and relaunch. The expected WebKit 2405 executable was absent. The existing 2359 executable ran successfully with the page brought to the foreground. |
| `node tools/test_procurement.mjs --m7-network --delivery --split` | At 360×800, 1.5 Mbps and 150 ms, 100/100 authenticated request loads and 100/100 quote comparisons finished within 3 s. Median, p95 and maximum were 233/335/432 ms for requests and 234/299/700 ms for comparisons. The editor retained the selected hotel and hybrid mode across panel navigation. Three private bids, approval, split receipts, 30 L shortfall and no supplier charge passed. T01 stays assigned to M8. |

Initial overlapping rehearsals saw a database timeout and a 503 at sign-in. Fresh serial runs passed. The performance numbers cover authenticated task refreshes with real API reads, excluding startup and OTP. Chrome rejected the disposable certificate for service-worker registration. Its unavailable warning was visible. Worker installation and replacement were verified separately on the normal loopback origin. The TLS fixture did not add a trusted certificate or alter browser security settings outside its isolated test process.

[Next acceptance steps](docs/M7.md#real-device-sign-off) require a trusted device test origin, Android Chrome and iPhone Safari in browser and installed modes, TalkBack and VoiceOver, and shared-device retests. Accessibility tree assertions do not establish spoken output. No public launch approval.

## M8 started locally · 21 December 2026

The founder explicitly authorised starting M8 while keeping W01–03 and LEPW03 open for physical M7 acceptance. The starting GitHub revision is 6d11886. This entry records the initial local slice. See [the desk walkthrough, owners and gaps](docs/M8.md). M9, hosted deployment and live activity remain closed.

- Added MFA-protected coverage operations, independent area review, private PostGIS zone creation and versioned suspension and activation. A zone change invalidates earlier reviews. The service continues to use existing supplier and agreement checks. The public M0 examples remain separate.
- Signed per-zone events link the reviewer and role, UTC time, reason, evidence, request ID and prior revision. Exports verify the sequence first. This work covers zone history only. Dashboard counts include qualified coverage, suppressed failed searches, current queues and a first rolling delivery measure.
- Local migrations through 0016_zone_reviewer, application-role readiness and two seed runs passed on the demo database. Counts agreed at eight organisations, 18 memberships, ten sites and 22 zone records, including the legacy example.
- API regression across ten modules initially passed 161 of 162. The route inventory correctly detected three new endpoints. Updated its exact allowlist and reran `python -m pytest tests/test_foundation.py tests/test_operations.py -q`. All 24 passed. Permission checks covered the second factor, denial of customer and supplier requests, restricted second reviewer, self-approval, stale and duplicate commands, out-of-bounds zones, stale offers, signature verification and small-group suppression.
- `python -m ruff check .` passed. Generated OpenAPI and TypeScript refreshed. A direct comparison with 6d11886 found all 74 prior paths and 98 prior schemas unchanged. New models have distinct names to preserve the M0 coverage types. The web type check and all three component tests passed. No physical phone was connected. The disposable certificate remained untrusted for Chrome worker installation.
- Biome lint passed across 33 files. `npm.cmd run build` completed with all four static pages. The local web service runs the rebuilt application. On a fresh isolated rollback API, `node tools/test_operations.mjs` passed in Chrome at 360 and 1440 px. The script checked both MFA steps, keyboard submission, no horizontal overflow, two separate reviewers, self-activation prevention, suspension, activation, audit download with linked events and creation of a paused zone. No scheduled jobs, fees or external messages were enabled.
- Project and brand checks passed with 48 PRD sections and 306 requirement IDs. The first slice left ZN04, EN05 and T04 open. See subsequent rehearsal evidence below.

## M8 local rehearsal · 21 December 2026

The desktop and mobile reviewer desk now includes staff case ownership, escalation, closure, reopening and an independent simulated notice retry. Existing bookings remain visible during a zone pause. A reviewer can inspect delivery and payment flags without changing a financial record. The scorecard separates measured simulation counts from unavailable commercial outcomes. See [runbook, evidence and owners](docs/M8.md).

- Applied 0017_rehearsal locally. Two seed runs matched at eight organisations, 18 users, 18 memberships, ten sites, 22 zones, four demo suppliers and 14 rules.
- API contracts gained four operations paths and nine new schemas. Compared with 6d11886, all 74 original paths and 98 original schemas were unchanged. OpenAPI generation and type checks, Biome across 35 files, all three component tests, Python dependency checks and the four-page Next build passed.
- The kit, Double L brand, menu, Gas, savings, schema, lock metadata and credential-pattern checks passed locally. The manual CI template remains inactive. No remote automation ran.
- Encrypted in-memory backup and restore reconciled 69 table counts, evidence hashes, journal links, role restrictions and a 50,000 kobo outstanding balance. Two replays and a rollback of write permissions followed by forward repair preserved the snapshot. Both isolated databases were released.
- Chrome at 360 and 1440 px passed MFA, keyboard operation, overflow, follow-up history, two-reviewer zone changes, restricted and full audit downloads and paused zone creation on the rollback server. The first cold request to the desk returned HTTP 503 and the rerun passed.
- T01 passed in Chrome 158.0.8127.38 at 360×800, 1.5 Mbps and 150 ms latency. After fixing a test selector that ran before the approval preview opened, all 100 authenticated request editor refreshes and all 100 quote comparisons met 3 s. Median, p95 and maximum were 233/281/417 ms and 233/330/862 ms respectively. These are warm workspace screens. Total review and approval passed with throttling and no horizontal scrolling. Three private bids, payment confirmation by the supplier's finance user and split delivery of 570 of 600 L produced a 30 L case with no supplier charge.
- Ruff and all 166 API tests passed after the per-receipt volume comparison and signed follow-up checks. Altering a case projection or a journal signature blocked audit export. The channel matrix uses simulated PWA, assistant, API, operations and scheduler entry points. It grants no live authority.
- The first standard browser suite passed nine of ten. A temporary operations report failure could obscure a successful second-factor check. The workspace now withholds the report while unavailable, keeps the verified session and offers a read-only retry. Authentication and authorisation errors still fail closed.
- After rebuilding, all ten Playwright checks passed on mobile and desktop, including a forced report 503 followed by successful retrieval. The website, workspace and normal simulation readiness routes returned HTTP 200. No rollback server remains active.

The local rehearsal is complete. M7 physical testing, trusted transport, independent release controls and the clean CI run remain open. Product and compliance must review the [remaining gaps](docs/M8.md) before M9. No live service, fee, deployment or future milestone was activated.

## Enterprise pricing and exact expiry · 22 December 2026

The founder-approved v2.1 amendment supersedes earlier pricing, trial and renewal assumptions. Earlier milestone results remain historical evidence. [Review instructions and change inventory](docs/PRICING_UPGRADE.md).

- The master PRD now has 48 sections and 318 unique requirements, including LEPA01–12. The reference checker passed. The generated Word and PDF versions contain all 12 IDs. Profile edition 6 uses public labels and excludes paid interview figures.
- Local migration 0018_service_terms applied to the demo and the repeat seed matched. Old plan records are retained. No prior OpenAPI operation or schema changed. The three additional operations cover the plan view, simulated changes and historical retrieval.
- Ruff and the full 175-test API suite passed. Injected time tests cover paid access, 14- and 30-day trials and a fixed pilot one microsecond before, at and after 15:00 WAT. They exercise contiguous and late renewals, pending evidence, duplicate confirmations, staff and site permissions, stale jobs, preserved history, assistant checks and rollback across expiry. The encrypted restore drill passed for 73 tables, signed commands, evidence, two replays and migration permission rollback and repair.
- The web build and TypeScript passed. A CSS selector order warning was cleared by reordering independent rules. Final Biome lint passed for 37 files. Three web component tests passed. Project quality checks passed for the kit, brand, service menus, Gas, savings, lock metadata and generated contracts.
- Rebuilt the portable preview. Chrome passed nine pricing sizes after fixing a stale pricing URL on leaving the panel, nine service-menu sizes and seven savings sizes. All six menus retain 15 working actions and 25 unavailable entries. Keyboard, focus return, comparison layout, local requests and public price checks are in the site tests.
- Re-ran the extended dual-role test separately. One company lost buyer trial rights and retained the free seller workspace. Chrome verified paywall focus return, fictional sample, trial, immediate end, retained site review download and the separate supplier view. The finance browser test with controls passed for the invoice, receipt, dispute, bilateral credit, redacted CSV and signed statement. An allocation reversal still required buyer approval after the trial ended.
- A Chrome site-switch check exposed duplicate draft controls. The draft editor and workspace now use distinct React keys. The strengthened check verifies a single editor, no inherited consent and an empty volume. Chrome passed offline drafts, stale worker replacement, lost response recovery, site change and sign-out purge at 360 and 1440 pixels in separate runs. The final workspace build, lint and type check passed.
- Some local requests timed out during testing. The rollback server logged cancelled queries. The initial desktop PWA login failed, and a retry encountered 503 responses. The desktop rerun passed after checking the local session route. On the normal demo, eight of ten standard browser tests passed initially. Both timeouts (mobile operations and desktop account scope) passed on the targeted rerun without changing assertions. This is functional evidence, not a latency benchmark.
- Normal demo restored. Website, workspace and API readiness all returned HTTP 200. Readiness reported simulation mode. No rollback session is running. No live processing, registration, automatic trial conversion, external messaging, commit or deployment.

LEPA01–07 have local verification evidence. LEPA08–12 retain open acceptance work for end-to-end reminder delivery, lifecycle coverage of outstanding transactions, physical device recovery, independent corporate settlement and automated end-of-trial reports. Existing site snapshots separate realised credits from open differences and unknown estimates. The simulation uses manual job execution and no provider. M0–M6 evidence is preserved. The M7 physical Android and iPhone checks and the [M8 release gates](docs/M8.md) remain open. No later milestone started.

## 22 December 2026 · ENT1 internal monthly close

Physical Android and iPhone installation, TalkBack and VoiceOver checks are deferred to pre-launch by founder decision. W01–03 and LEPW03 remain open. Browser regression continues. Do not grant physical sign-off from an emulator. No M8 acceptance, M9 decision, pilot-control review or external activity is implied by the local ENT1 selection.

[Try the two-person close](docs/ENT1.md). The simulated buyer can propose a budget, stage records privately, compare receipt and invoice amounts, assign outstanding cases and submit costs to an independent reviewer. Recognition requires a signed version. Credits and price comparisons cannot both benefit the same line. Controlled reopening preserves earlier snapshots. A later offset cannot exceed the original recognised amount. Ask Litrava explains the selected site and cites its month and revision. No orders, payment instructions, supplier invitations or shared obligations are created by import.

- Applied additive 0019_finance_close locally. The seed ran twice with identical counts. The generated interface has 83 paths. All 80 earlier path declarations were unchanged in the generated TypeScript comparison. Existing committed OpenAPI operations and schemas were also unchanged.
- In apps/api, `python -m ruff check .`, `python -m pytest -q --tb=short` (178 passed) and `python -m app.recovery` passed. The encrypted restore covered 75 tables, signatures, two replays, permission rollback and forward repair. After tightening closed snapshot retrieval and the WAT month boundary, `python -m pytest -q tests/test_enterprise.py` passed all four tests including a new final-write expiry rollback. The full run preceded those final refinements.
- The production Next.js build and TypeScript passed. Biome lint passed for 39 files after four template-string style suggestions were applied. `python tools/quality_m8.py` and `npm run test:web` passed for project, brand, generated types and three component tests.
- `node tools/test_enterprise.mjs` passed in a fresh rollback-only browser session. Desktop preparer at 1440 px and reviewer at 360 px exercised independent approval, preview, import, costs, signing and JSON download without horizontal overflow. ₦240,000 applied credit less ₦250,000 documented costs gave a negative ₦10,000 result. API tests additionally covered the ₦40,000 next-period offset and missing costs. The rehearsal was rolled back.

At the end of this first rehearsal ENT1 remained in progress. The first template supports five single-drop lines per bounded CSV or Excel tab-separated batch. Native workbook parsing, cross-site allocations, multi-drop import matching, portfolio invitation staging, scoped external audit rooms, commercial reporting and the complete historical and offboarding rehearsal remain unverified or unbuilt. Keep supplier verification, independent approvals, free participation, software expiry and all launch controls. Continue with these gaps before requesting formal ENT1 acceptance. No deployment, commit, push or live service.

The normal demo API was restored and reported simulation mode. Website, workspace and readiness URLs all returned 200. `npm run test:e2e -- --retries=1` passed all ten standard tests on their first attempt, including account isolation, operations MFA, coverage, outage recovery and keyboard navigation on mobile and desktop.

## 22 December 2026 · ENT1 portfolio controls

The next local increment covers multi-site financial consolidation, values-only Excel import, bulk supplier invitation review and named invoice access. See the [walkthrough](docs/ENT1.md). The demo remains simulated. No live billing, supplier contact, subscriptions charged, public links or production services.

- Applied additive 0020_enterprise_access on the normal local simulation database. Two seed runs returned the same counts. Generated TypeScript has 91 paths and 128 schemas. All 83 earlier path declarations and 114 earlier schema declarations compared unchanged.
- Ruff passed. The isolated API and PostgreSQL suite passed 183 tests. The recovery exercise passed an encrypted 79-table restore, evidence hashes, command signatures, permission isolation, two replays, permission rollback and forward repair.
- The two-site test produced ₦220,000 net with both centres signed. The limited reviewer saw ₦230,000 at one centre only. Partial scope suppresses consolidated net until every included site has signed with costs. The local 200-code preview excluded 20 rows and created exactly 180 simulated invitation messages after confirmation and replay. Named invoice tests covered scope, revocation, expiry and removal of the recipient.
- Native XLSX conversion matched the CSV example. A separate in-memory check accepted numeric litres, a shared string and a serial date and rejected a hidden row, duplicate cell coordinates and an invalid string index. The template supports one visible worksheet, up to five complete single-drop rows, 128 KiB compressed and 1,350 characters mapped.
- `git diff --check`, `python tools/quality_m8.py` and all three `npm run test:web` tests passed. The quality script checked project rules, brand, menus, Gas, savings, dependency metadata, tracked credential patterns and generated contracts.
- Biome lint passed for 41 files. The production Next.js build and TypeScript passed. `node tools/test_enterprise.mjs` passed in an isolated rollback session at 1440, 360 and 320 px. Three users exercised the Excel workflow, independent sign-off, evidence download, scoped totals, invitation selection, read-only review and revocation without horizontal overflow. The temporary API shut down and the ordinary demo was restored.
- The first readiness wait timed out during restart. Subsequent checks returned 200 on the website, workspace, workbook download and API readiness in simulation mode. `npm run test:e2e -- --retries=1` reported six first-pass successes including all five desktop tests, two mobile retry passes and two mobile failures. The mobile failures showed coverage and storage timeouts. After confirming normal endpoint responses, `npm run test:e2e -- --project=mobile` passed all five without retries or timeout changes. All ten checks therefore passed across runs. Intermittent local latency remains a risk. No physical phone acceptance was performed.

At this point in the rehearsal, shared costs still required manual allocation. The next increment addressed multi-drop matching, commercial reporting, a historical trial and offboarding. Auditors use existing named site recipients in this demo. Independent external auditor onboarding is outside this implementation. Keep M8 acceptance, M9 founder review and pre-launch physical Android and iPhone checks open. ENT2 has not started.

## 22 December 2026 · ENT1 joint purchases and acceptance rehearsal

The requested local engineering increment covers allocation, multi-drop matching, subscription reporting, a historical close and offboarding. [Open the rehearsal](docs/ENT1.md). Earlier entries reflect the state at the time. No actual supplier or customer was contacted.

- Signed site histories remain the only source of consolidated results. A confirmed batch reserves source identifiers once and writes all site drafts in one transaction. The director cannot sign their own draft. Each site receives just its portion. The new endpoints reuse migration 0020. Generated declarations grew from 91 to 94 paths and from 128 to 137 schemas. All prior path and schema declarations compared unchanged.
- The 90-day synthetic trial covered three purchase orders, two sites, six signed statements, an unrelated buyer and a supplier. The controls reconcile ₦3,600,000 billed to ₦3,120,000 paid, ₦240,000 credited and ₦240,000 disputed. Verified credits and rate improvements total ₦340,000. Documented costs total ₦330,000.03. Net is ₦9,999.97. No unresolved dispute was counted as a saving. This is synthetic test evidence only.
- Exact expiry disabled consolidation, batch writes and premium review. Retained evidence stayed unchanged and the removed reviewer's session could no longer read it. The MFA operations report separated modelled software income from booked MRR of ₦0 and measured one timely renewal and one lapse in a two-term cohort.
- Ruff passed. The initial test for the restricted reviewer used the wrong login helper. It was corrected to complete the existing two-step MFA flow. Full runs encountered intermittent storage errors in finance, coverage and zone tests. All three and the new acceptance tests passed together on a six-test rerun without changing timeouts.
- Biome lint passed on 41 files after ordering two CSS rules. The production Next.js build and TypeScript passed before that ordering-only cleanup. `python tools/quality_m8.py`, `npm run test:web` (3 passed), and the separate staged kit, brand, Gas, menu and savings checks passed. The GitHub version retains synthetic policy fixtures and omits internal pricing assumptions and unrelated reference material.
- `node tools/test_enterprise.mjs` passed against the rollback service at 320, 360, 390 and 1440 pixels. It covered independent sign-off, workbook import, restricted read and revocation, bulk invitations, cross-site allocation, receipt totals, the MFA subscription report and viewport bounds. The temporary server was stopped and the normal demo API restored.
- Final serial run in apps/api with the local isolated database passed all 186 tests in 404.30 seconds (`python -m pytest -q --tb=line`). The subsequent `python -m app.recovery` encrypted restore passed for 79 tables, evidence hashes, signed commands, permission isolation, two replays and rollback with forward repair.
- After restoring the normal API, the website, workspace and readiness checks returned HTTP 200 in simulation mode. One initial anonymous session probe returned 503, followed by the expected 401. All ten desktop and mobile tests passed in one `npm run test:e2e` run without retries. Physical Android and iPhone acceptance stays deferred to pre-launch.

The six local tasks have evidence. Formal ENT1 approval remains gated by M8 acceptance, M9 founder review and pilot controls. The example uses one receipt per destination and two to five destinations per allocation, one locked shared-cost schedule per site month, named internal audit recipients and simulated software rates. No live transactions, supplier fees, customer data or outbound messages. Staff time and days to agreement remain unmeasured. Review these limits and the test evidence before a separate ENT2 decision. No ENT2 development or deployment.

## 22 December 2026 · ENT2 operating controls

The founder selected local ENT2 engineering after the ENT1 rehearsal. See the [walkthrough](docs/ENT2.md) and [access rules](docs/API.md). LEEN07–09 have local evidence. AU10 has a manual stock example only. E1, G1 and real sector trials remain deferred.

- Applied additive migration `0021_operating_evidence` to the local PostgreSQL demo. Running the seed twice returned the same counts. The API adds two paths for the operating desk and board without changing the 94 existing paths. A direct comparison against HEAD found all 139 existing OpenAPI schemas unchanged and 10 new definitions.
- In apps/api, Ruff fixed one import order and passed. `python -m pytest -q --tb=line` passed 189 tests in 521.54 seconds including the three operating scenarios in `tests/test_usage.py`. These cover the 20 L variance, unsupported ratios, paired transfers, stale and duplicate commands, independent review and appeal, expiry, site scope, an assistant citation and reconciliation to a signed invoice.
- `python -m app.recovery` passed the encrypted restore with 80 tables, evidence hashes, signed commands, permission isolation, two replays, rollback and forward repair. The disposable databases were released.
- `python tools/quality_m8.py` passed project, brand, menu, Gas, savings, lock, credential pattern and generated contract checks for the local tree. All three `npm run test:web` checks passed. Biome lint checked 43 files and `next build --webpack` passed with TypeScript.
- In Chrome against the isolated rollback service, `node tools/test_enterprise.mjs` passed the director and approver journeys at 1440 and 360 pixels. Checked evidence confirmation, missing independent proof, self-resolution denial, a second reviewer's decision and restricted board access. Also passed the ENT1 close, import, invitations, 320 px auditor revocation, 390 px allocation review and MFA reporting. The screenshots prompted a singular record label and a fix for adjacent values and labels. Rebuilt and reran the full rehearsal successfully including the new 1440 and 360 px metric spacing assertions. Screenshots are available locally under `.local/qa/ent2-desktop.png` and `.local/qa/ent2-mobile.png`.
- Restored the ordinary simulation API after rolling back the browser session. Website, workspace and readiness returned HTTP 200. The first anonymous session warm-up gave 503 and the next gave the expected 401. All ten tests in `npm run test:e2e` passed in 6.3 minutes. Five follow-up anonymous probes returned 401 in under 115 ms each. The intermittent cold-start error has no confirmed root cause. `node tools/test_savings.mjs` passed seven viewport sizes.

**Remaining decisions** — Review the fictional balances, data quality rules and independent case workflow before formal acceptance. Keep M8 acceptance, M9 founder review, ENT1 approval and sector clearance open. Physical Android and iPhone acceptance remains suspended until pre-launch. Manual historical evidence cannot validate real receipt, equipment, benchmarks or corrections. No sensors, issuer connections, live billing, purchases, deductions or external messages were enabled. ENT3 remains unstarted pending a separate decision.
