# LitravaEnergies | Start here

The independent marketing site and the application including M7 reliability controls run locally. All data and activity are simulated. The proposed Lagos State launch has no recorded regulatory clearance.

Phase 1 targets Lagos State, Nigeria. Phase 2 covers Abuja and Port Harcourt. Phase 3 covers other commercially viable Nigerian cities. Each market requires independent local validation. No phase grants permission to trade. Read [Geographical coverage](docs/COVERAGE.md) for setup, sample locations, supplier rules and limitations.

## Review Enterprise v2.0

Buyers can keep trusted suppliers or discover new suppliers through LitravaEnergies where their agreements allow. Both routes support delivered price comparisons, delivery checks and invoice review.

Open [Estimate savings](http://127.0.0.1:4500/) for a private scenario or use the [M7 walkthrough](docs/M7.md) to try the workspace, offline drafts and buyer plans. All suppliers and basic buyers participate free at launch. [Current evidence](STATUS.md) identifies remaining device checks and deferred Enterprise work. In a fresh ZIP, run `python tools/setup_local.py` to create local secrets before [starting the application](docs/LOCAL.md).

## Service navigation

Open Diesel, Gas, Fleet, Aviation, Enterprise or For suppliers in the header. On mobile open Menu and expand a section. The 23 Coming Soon entries are information only. The 13 interactive previews use fictional records and the calculator runs locally. See [the service catalogue](docs/SERVICES.md#service-navigation-in-v192) and [website checks](website/qa/CHECKS.md).

### Four website chapters

Open [the local site](http://127.0.0.1:4500/) or the [portable preview](website/LitravaEnergies_Preview.html). Choose Gas in the desktop header or expand Gas in the mobile menu. **Compare Energy Costs** works locally without signing in. The three Coming Soon rows have no actions. Use chapter 02 and **Explore Gas** for fictional buyer, supplier and five-branch exercises.

The [Gas specification](docs/GAS_MARKETPLACE.md) and [upgrade guide](GAS_WEBSITE_PROMPT.md) cover GS01–28. Application stages GAS0–4 remain deferred. The [local upgrade record](docs/UPGRADE_1_9_1.md) lists files, checks and limits. Keep the separate application and the v1.7 evidence intact.

## Version 1.7 · Lagos delivery plan and Abuja research

Open the 90-day brief (internal copy) and [study templates](research/README.md). The proposed launch remains Lagos State prepaid diesel. A separate Abuja study concerns CNG, industrial demand and electricity generation. No gas orders, payments, introductions or confirmed site coverage.

| Need | Start here |
| --- | --- |
| Existing checkout | [Upgrade block](ABUJA_BUILD_PROMPTS.md). Merge selectively and preserve local code, statuses and migrations. |
| New project | [START_HERE](START_HERE.md), [First build](BUILD_PROMPTS.md) and [delivery plan](BUILD_PLAN.md) |
| Product | [PRD](PRD.md), Word PRD (internal copy), PDF PRD (internal copy), [tracker](requirements.csv) |
| Private network | [Enterprise plan](docs/ENTERPRISE.md), enterprise Word file (internal copy) |
| Gas | [Gas plan](docs/GAS.md), [Codex prompts](GAS_BUILD_PROMPTS.md), [Abuja study](docs/ABUJA.md) |
| Industry adviser | Discussion PDF (internal copy) and editable review (internal copy) |
| Customers | [current profile](customer/Profile_v5.pdf), [editable copy](customer/Profile_v5.docx) and [print notes](customer/PRINT.md) |
| Demo | [Offline website](website/LitravaEnergies_Preview.html) → Gas → Compare energy costs. Try Private network → Review an invoice as well. |

See [what changed and what is pending](docs/UPGRADE_1_7.md). The current Markdown and evidence tracker govern this checkout. Internal snapshots are omitted. Keep internal plans, pricing and research private. Only the customer profile is intended for prospective customers.

## Version 1.4.2 · Marketing imagery

The opening scene shows an independent supplier’s unbranded tanker alongside diesel storage tanks. Scroll to see a customer vehicle on a city road and then the aircraft engine. The scenes can work across states. Location labels and the site selector still describe the proposed Lagos State pilot.

## Version 1.4.1 · Roadmap note

[Solar](docs/EXPANSION.md) is a long-term direction only. It stays outside this website.

## Try all four sectors

Open [the offline website](website/LitravaEnergies_Preview.html) in a browser. No login or installation is needed. All examples are fictional.

- **Explore Diesel** — Compare offers at five Lagos State sites, review a delivery shortfall and estimate generator fuel costs and time to reserve.
- **Explore Gas** — Compare example LPG offers, inspect five stock targets and reconcile a weight difference.
- **Explore Fleet** — Calculate mileage, investigate a fuel-card charge and compare station costs with and without a detour.
- **Explore Aviation** — Review a ticket discrepancy and compare private Jet A-1 offers with different payment terms.

Read the [service catalogue](docs/SERVICES.md), [diesel plan](docs/DIESEL.md), [petrol fleet plan](docs/FLEET.md), [Lagos coverage](docs/COVERAGE.md), [aviation plan](docs/AVIATION.md) and [PRD v0.23](PRD.md). The tracker has 306 requirements. No roadmap feature becomes live by appearing in this preview.

## Try M6 · Ask LitravaEnergies

Open [the workspace](http://127.0.0.1:3000/workspace) as household **00000000004**. Select **Ask LitravaEnergies**, then try “Who can deliver 600 L every Friday?” See the [assistant walkthrough](docs/M6.md) for follow-ups, evidence, spending reviews and simulated support.

## Try M5 · Finance and evidence

Open [the workspace](http://127.0.0.1:3000/workspace) and follow [the reconciliation rehearsal](docs/M5.md). Import a fictional ₦1 million invoice, match a confirmed receipt, agree a credit note and inspect a redacted site report. Operations can review the monthly simulation scorecard.

## Try M4 · Approval through delivery

Open [the workspace](http://127.0.0.1:3000/workspace) and use the [hotel delivery rehearsal](docs/M4.md). Create as **00000000017**, compare as **00000000013**, then approve a single simulated booking. The winning supplier confirms stock, supplier finance checks the payment report and only the supplier can record departure. Try the 570 L receipt against a 600 L request.

With the installed dependencies, run `python -m pytest -q -p no:cacheprovider tests/test_bookings.py` from apps/api in the Python environment with DB_PORT=55433. For browser testing use the [isolated test API](docs/TESTS.md#m4-rehearsal) and run `node tools/test_procurement.mjs --delivery` from the root with PLAYWRIGHT_CHANNEL=chrome. Restore the [regular local API](docs/LOCAL.md) after the rehearsal.

## Try M3 · Compare private diesel quotes

Use the [hotel rehearsal](docs/M3.md) in the [local workspace](http://127.0.0.1:3000/workspace). Sign in as **00000000017** and open **Diesel requests** at Harbour Hotel. Try the 600 L hybrid request or switch to Restricted Annex to test the exclusive agreement. All quotes are entered manually and the M3 walkthrough stops at preview before the separate M4 approval.

## Try M2 · Private trading relationships

Open [the workspace](http://127.0.0.1:3000/workspace) in two browser profiles and use **00000000001** for the buyer and **00000000005** for its supplier. Follow the [M2 walkthrough](docs/M2.md) for invitations, selected historical balances, signing and commercial restrictions. Run the latest migration, seed and build before restarting older installations.

## Try M1 · Sign-in and site access

Open the [local workspace](http://127.0.0.1:3000/workspace). Use **00000000001**, select **Request code**, open the local inbox and enter the code. See the [role directory and two-window walkthrough](docs/M1.md) for site access, staff invitations, revocation and supplier checks. Existing M0 installations need the new migration and seed before starting the updated app.

## Run the local application

Read [Setup, restart, verification and troubleshooting](docs/LOCAL.md) for the locked install, migrations and outage drills. **On this Windows machine** use the [native restart instructions](docs/LOCAL.md#restart-this-windows-workspace-without-docker) on port 55433. For an installed Compose workspace, run these commands in separate PowerShell terminals from the folder containing this file.

1. Start the database with `docker compose --env-file .env up -d --wait db`.
2. Start the API with `cd apps/api` then `.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000`.
3. Start the web app with `npm.cmd run dev:web`.

Open the [pilot](http://127.0.0.1:3000/), confirm **Simulation** and select **Refresh**. Check [API health](http://127.0.0.1:8000/api/v1/health) and [database readiness](http://127.0.0.1:8000/api/v1/ready). Stop each server with Ctrl+C, then run `docker compose --env-file .env stop db` to keep the database.

## Run the website

From the project folder, run these commands in PowerShell. On macOS or Linux use python3.

```powershell
python tools/build_site.py
python tools/test_site.py
python website/tools/portable.py
python tools/preview_site.py
```

Open [the local preview](http://127.0.0.1:4500/). Stop with Ctrl+C. Run the preview command again after edits to rebuild and reload the snapshot. In VS Code, use **Tasks: Run Task** and pick **Build website**, **Test website** or **Preview website**. Stop a running preview with **Tasks: Terminate Task**.

The build writes 24 public files to dist/site. The preview reads only this list and serves it on loopback. The tests compare SHA-256 hashes across two builds, remove a required asset in an isolated copy and verify public and missing routes on an ephemeral loopback port. The portable command regenerates [the offline preview](website/LitravaEnergies_Preview.html) separately.

Select **Explore Diesel** and **Compare sample quotes** to see the 600 L example. Change the 3 pm deadline to noon and reset it. Select **Play journey** or scroll to the fleet and aviation examples. Use **Diesel** to return. See [browser checks](website/qa/CHECKS.md). With the preview running, local npm dependencies installed and Chrome available, run `node tools/test_preview.mjs` in another terminal to check the website and its standalone export.

## Use the project workflow

Open this entire folder in VS Code. The root [SKILL.md](SKILL.md) describes the workflow. Codex reads its project copy in `.agents/skills/litrava-energies/SKILL.md`. Keep the .agents directory when extracting or moving the project.

Try this in Codex for a read-only first review.

```text
Use $litrava-energies to check the approved Double L branding and report the next planned milestone. Do not change any files.
```

If the shortcut is unavailable, ask Codex to read the root SKILL.md and follow it for the same review. After editing the root file, run `python tools/sync_skill.py` and then `python tools/verify_kit.py`.

## Design and website

The founder selected the refined **Double L** on 14 December 2026. Open [the brand guide](BRAND.md), [the visual standards](LitravaEnergies_Brand_Guide.pdf) or [the design prompts](DESIGN_PROMPTS.md). Approved vectors, app icons, typography and colour tokens live in [brand](brand/README.md).

Open [the portable website](website/LitravaEnergies_Preview.html) locally. For layout changes use the design prompts. For static build tooling use SITE in the build guide. After approved asset changes run `python tools/sync_brand.py` and `python tools/verify_brand.py`. This preview is separate from the M0 application.

## Start in VS Code

1. Extract the complete ZIP into a writable location. Open the **LitravaEnergies** folder with File → Open Folder. In Explorer you should see README.md, AGENTS.md and PRD.md together. Keep the dotfiles. For an existing project, merge instructions, ignore patterns and settings before copying anything over it.
2. Install the official [Codex extension for VS Code](https://developers.openai.com/codex/ide/) and sign in. The extension is for development. The demo needs no paid AI credentials, cloud database, SMS account or production secrets.
3. Read [STATUS.md](STATUS.md) for verified work and [BUILD_PROMPTS.md](BUILD_PROMPTS.md) for milestone boundaries. Keep private research and credentials outside this public repository.
4. For the optional no-network kit check, use Python 3.11+ and run `python tools/verify_kit.py` from here. On macOS/Linux use `python3` if needed, on Windows `py -3`. You can also use Terminal → Run Task → LitravaEnergies: Verify project documents. This checks the documents and samples only.
5. For building, have Git, Node.js 24, npm, Python 3.12 with venv and Docker Compose v2 available. See the local setup guide above and the tested versions in STATUS.md.
6. After each milestone, review the evidence in [STATUS.md](STATUS.md), try the demo, save the changes, then use the continuation prompt. Never paste real credentials, contracts or statements into the project or the coding assistant.

## Where to look

| File | Purpose |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Instructions for the coding agent |
| [PRD.md](PRD.md) | Full 48-section product baseline in Markdown |
| [BUILD_PLAN.md](BUILD_PLAN.md) · [requirements.csv](requirements.csv) | Ordered work and coverage tracker for numbered requirements |
| [Architecture](docs/ARCHITECTURE.md) · [Data](docs/DATA_MODEL.md) · [API](docs/API.md) | Implementation decisions, persistence, permissions and transport |
| [User journeys](docs/EXPERIENCE.md) · [Rules](docs/WORKFLOWS.md) · [Assistant](docs/ASSISTANT.md) | UX states, business decisions and AI limits |
| [Release policy](docs/RELEASE.md) · [Operations](docs/OPERATIONS.md) · [Pilot checklist](docs/PILOT_CHECKLIST.md) | Security, decisions, privacy, pilot and operational readiness |
| [QA](docs/TESTS.md) · [Expansion](docs/EXPANSION.md) | Demonstration script, automated checks and future services |
| [Decisions](docs/DECISIONS.md) | Proposed engineering defaults and unresolved business decisions |
| [Schemas](contracts/README.md) · [Sample data](fixtures/README.md) | Machine-readable starting contracts and deterministic examples |

## Longer-term product goal

On a phone, a buyer requests 600 L of diesel, gets private offers, sees why the best on-time option costs ₦766,000, approves that specific version and reconciles a short delivery. A separate supplier records payment and arranges delivery. A new buyer can ask the assistant for suitable suppliers without placing an order. Every screen and outbound adapter stays in simulation. Details and failure cases are in the QA plan.

This is the public engineering copy. Commercial inputs are synthetic. Internal research, plans and correspondence remain private.

## Enterprise v2.0

All supplier participation and basic buying are free at launch. Never post, accrue or simulate a supplier liability, even for a new introduction, dispute closure, repeat order or historic approval. Preserve freight, tax, private terms and direct supplier settlement. Only buyer organisations can choose Business, Enterprise or contracted Enterprise Plus software. Keep onboarding, training and integrations separate. No live billing, public price, paid ranking or guaranteed savings.

[Try M7](docs/M7.md) · [Commercial assumptions](docs/COMMERCIAL_MODEL.md) · [Enterprise gates](BUILD_PLAN.md) · [Evidence](STATUS.md) · [Profile](customer/Profile_v5.md)

### Pricing and access · v2.1

PRD v0.23 and LEPA01–12 govern pricing. Show Free at ₦0, Business and Enterprise with Request pricing, and Enterprise Plus with Custom pricing. Keep interview figures internal. Confirmed premium terms end immediately at the exclusive UTC end. Recheck protected reads, writes, AI, jobs and reconnects. Preserve fuel agreements, ordinary orders, history, disputes and free supplier access. No live trials, payments or messages.

### ENT1 · Local monthly close

Review diesel history with Excel imports, shared-cost allocation, multi-site receipts, independent sign-off, private invitations and restricted invoice access. The full operations reviewer can model recurring software revenue and review renewal and churn counts. Physical Android and iPhone acceptance is deferred until pre-launch. See the [rehearsal](docs/ENT1.md).

### ENT2 · Operating controls

In the [buyer workspace](http://127.0.0.1:3000/workspace) open Operating controls to reconcile historical tank balances, generator hours, transfers and existing-card evidence. Review exceptions independently and compare authorised site results in the board pack. See the [local walkthrough](docs/ENT2.md).
