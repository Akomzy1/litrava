# LitravaEnergies | Start here

The independent marketing site and the application through M5 run locally. All data and activity are simulated. The proposed Lagos State launch has no recorded regulatory clearance.

Phase 1 targets Lagos State, Nigeria. Phase 2 covers Abuja and Port Harcourt. Phase 3 covers other commercially viable Nigerian cities. Each market requires independent local validation. No phase grants permission to trade. Read [Geographical coverage](docs/COVERAGE.md) for setup, sample locations, supplier rules and limitations.

## Version 1.4.2 · Marketing imagery

The opening scene shows an independent supplier’s unbranded tanker alongside diesel storage tanks. Scroll to see a customer vehicle on a city road and then the aircraft engine. The scenes can work across states. Location labels and the site selector still describe the proposed Lagos State pilot.

## Version 1.4.1 · Roadmap note

[Solar](docs/EXPANSION.md) is a long-term direction only. This documentation update leaves the current build and all three website chapters unchanged.

## Try all three sectors

Open [the offline website](website/LitravaEnergies_Preview.html) in a browser. No login or installation is needed. All examples are fictional.

- **Explore Diesel** — Compare offers at five Lagos State sites, review a delivery shortfall and estimate generator fuel costs and time to reserve.
- **Explore Fleet** — Calculate mileage, investigate a fuel-card charge and compare station costs with and without a detour.
- **Explore Aviation** — Review a ticket discrepancy and compare private Jet A-1 offers with different payment terms.

Read the [service catalogue](docs/SERVICES.md), [diesel plan](docs/DIESEL.md), [petrol fleet plan](docs/FLEET.md), [Lagos coverage](docs/COVERAGE.md), [aviation plan](docs/AVIATION.md) and [PRD v0.17.1](PRD.md). The tracker has 208 requirements. No roadmap feature becomes live by appearing in this preview.

## Try M5 · Finance and evidence

Open [the workspace](http://127.0.0.1:3000/workspace) and follow [the reconciliation rehearsal](docs/M5.md). Import a fictional ₦1 million invoice, match a confirmed receipt, agree a credit note and inspect a redacted site report. Operations can review the monthly simulation scorecard.

## Try M4 · Approval through delivery

Open [the workspace](http://127.0.0.1:3000/workspace) and use the [hotel delivery rehearsal](docs/M4.md). Compare as **00000000013**, then approve a single simulated booking. The winning supplier confirms stock, supplier finance checks the payment report and only the supplier can record departure. Try the 570 L receipt against a 600 L request.

With the installed dependencies, run `python -m pytest -q -p no:cacheprovider tests/test_bookings.py` from apps/api in the Python environment with DB_PORT=55433. For browser testing use the [isolated test API](docs/TESTS.md#m4-rehearsal) and run `node tools/test_procurement.mjs --delivery` from the root with PLAYWRIGHT_CHANNEL=chrome. Restore the [regular local API](docs/LOCAL.md) after the rehearsal.

## Try M3 · Compare private diesel quotes

Use the [hotel rehearsal](docs/M3.md) in the [local workspace](http://127.0.0.1:3000/workspace). Sign in as **00000000013** and open **Diesel requests** at Harbour Hotel. Try the 600 L hybrid request or switch to Restricted Annex to test the exclusive agreement. All quotes are entered manually and the M3 walkthrough stops at preview before the separate M4 approval.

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
3. Read [STATUS.md](STATUS.md) for verified work and [BUILD_PROMPTS.md](BUILD_PROMPTS.md) for milestone boundaries. Keep the repository private.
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

This package is internal. Pricing and performance figures are hypotheses. The contact letter in PRD §48 is an unsent draft.
