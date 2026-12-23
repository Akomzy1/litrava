# Local simulation

Open the directory containing `compose.yaml`, `package.json` and `BUILD_PROMPTS.md`. Use one terminal per foreground server. All URLs use 127.0.0.1. Use only synthetic data. Never share .env, .local or database volumes.

## Restart this Windows workspace without Docker

Docker Desktop lost its engine connection while Compose was waiting for the database. The tested local alternative uses PostgreSQL 17.11 and PostGIS 3.7.0 under .local. It has a separate data directory and port, so the Compose volume and any system PostgreSQL service remain independent. Use one database at a time. On this machine, start or restart from PowerShell in the repository root.

```powershell
$env:DB_PORT='55433'
python tools/windows_db.py start
cd apps/api
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

For [M1 sign-in](M1.md), [M2 private agreements](M2.md), [M3 diesel requests](M3.md), [M4 delivery records](M4.md), [M5 finance](M5.md) [M6 assistant](M6.md) and [M7 reliability](M7.md), rebuild the application with `npm.cmd run build` in the root after stopping any older web process. The migration and seed can be repeated.

In two more root terminals use `npm.cmd run start:web` after a production build and `python tools/preview_site.py`. Stop all three with Ctrl+C, then run `python tools/windows_db.py stop` from the root. For the database outage drill substitute these Windows start and stop commands for the Compose equivalents. Set **$env:DB_PORT='55433'** in each new PowerShell terminal running native database commands, API tests, migrations or seeds. Use a fresh terminal without this override for Compose. The VS Code database tasks target Compose.

For a new native setup, follow the Windows dependency instructions below up to the Compose command. The optional runner expects a standard 64-bit PostgreSQL 17 installation under Program Files. It copies the required binaries to .local and verifies the official PostGIS archive against the SHA-256 recorded in tools/windows_db.py. This workspace already has the archive. On a new machine only, download it before the first start.

```powershell
New-Item -ItemType Directory -Force .local | Out-Null
curl.exe -fL https://download.osgeo.org/postgis/windows/pg17/postgis-bundle-pg17-3.7.0x64.zip -o .local/postgis.zip
$env:DB_PORT='55433'
python tools/windows_db.py start
Push-Location apps/api
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m app.seed
Pop-Location
```

## Setup on Windows with Compose

Install Node 24 with npm, Python 3.12 with venv, Docker Desktop with Linux containers and Docker Compose. Start the Docker engine. Use PowerShell. If the Python launcher cannot find 3.12, replace `py -3.12` with `& 'full path to your Python 3.12 executable'`. Activation is optional with explicit interpreter paths.

```powershell
py -3.12 -m venv apps/api/.venv
$api = (Resolve-Path apps/api/.venv/Scripts/python.exe).Path
& $api tools/setup_local.py
& $api -m pip install -r apps/api/requirements.lock
npm.cmd ci --no-fund --no-audit
npx.cmd playwright install chromium
docker compose --env-file .env up -d --wait db
Push-Location apps/api
& $api -m alembic upgrade head
& $api -m app.seed
Pop-Location
```

With Chrome already installed, skip the Chromium download and set `$env:PLAYWRIGHT_CHANNEL='chrome'` in the test shell. If npm needs the Windows trust store, use `$env:NODE_USE_SYSTEM_CA='1'` before installation. Keep TLS verification on.

## Setup on macOS and Linux

Use equivalent versions with Compose. These commands are provided for portability and have not been run on those platforms.

```sh
python3.12 -m venv apps/api/.venv
. apps/api/.venv/bin/activate
python tools/setup_local.py
python -m pip install -r apps/api/requirements.lock
npm ci --no-fund --no-audit
npx playwright install chromium
docker compose --env-file .env up -d --wait db
(cd apps/api && python -m alembic upgrade head && python -m app.seed)
```

The setup command adds only missing settings and empty secrets. It does not rotate credentials. The first Compose start creates a named database volume, installs PostGIS and provisions two databases and separate roles. Use the same environment file across restarts. Alembic and the seed use the owner role. The server uses the restricted API role. Migrations run only on request. The seed is safe to repeat.

## Start and restart

1. From the repository root run `docker compose --env-file .env up -d --wait db`. Use `docker compose --env-file .env ps` to check health.
2. In a separate PowerShell window, run the API.

```powershell
cd apps/api
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

3. In a fresh root terminal run `npm.cmd run dev:web`. For a production build on the same port, stop dev first and run `npm.cmd run build` followed by `npm.cmd run start:web`.
4. For the independent website, run `python tools/preview_site.py` in another root terminal. It can run alone without any app dependencies.

On macOS/Linux use `npm` in place of npm.cmd and `python` in place of .venv\Scripts\python.exe after activating the venv. Windows activation from apps/api is `.\.venv\Scripts\Activate.ps1` if allowed by your shell policy. In VS Code, **Tasks → Run Task** lists the website, Compose, migration, seed, app and test commands.

Open the [pilot](http://127.0.0.1:3000/). Confirm **Simulation** and **Lagos State, Nigeria**, then use **Refresh**. API should say **Available** and Database should say **Ready**. The timestamp is Lagos time. Check [process health](http://127.0.0.1:8000/api/v1/health), [database readiness](http://127.0.0.1:8000/api/v1/ready) or the [proxied result](http://127.0.0.1:3000/api/v1/ready). Open **Explore the website** to visit the independent [marketing site](http://127.0.0.1:4500/). No login or real transaction is available.

To stop, press Ctrl+C in each server window or use **Tasks → Terminate Task**, then run `docker compose --env-file .env stop db`. This preserves the data. To restart, repeat steps 1–4. Run the explicit migration command again when migrations change.

## Coverage preview

Before starting an upgraded workspace, run both geography migrations with the documented upgrade command and run the idempotent seed. Use [the location walkthrough](COVERAGE.md) to check the catalogue, multiple sample sites, the Mainland and Island comparisons and unserved points. Service health is independent of supplier availability.

## Verify

Use a separate root terminal with the three servers and database running. Run the production build before starting the production web server. Avoid running a second web server alongside it.

```powershell
python tools/verify_kit.py
python tools/verify_brand.py
python tools/test_site.py
Push-Location apps/api
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pytest -q
Pop-Location
npm.cmd run schema:check
npm.cmd run lint
npm.cmd run typecheck
npm.cmd run test:web
npm.cmd run test:e2e
node tools/check_stack.mjs connected
```

Pytest checks the identity and marker of litrava_test before applying migrations. It never resets the demo database. To regenerate contracts after an intentional API change, use `npm.cmd run schema` and review both generated files. The check compares those files with FastAPI and the generated TypeScript declarations. Playwright covers 360 and 1440 CSS pixels. The stack check saves real-service screenshots under .local/qa.

For the outage drill, stop only this project's database with the stop command above. Run `node tools/check_stack.mjs database-off`. Health stays at 200, readiness returns 503 and the page offers **Retry**. Restart the database and retry. Stop only the API, then run `node tools/check_stack.mjs api-off`. The web proxy should return 502, with **API unavailable** and Database **Unchecked**. Restart the API, press **Retry** and run the connected check again. The marketing website should work throughout.

## Troubleshooting

- If the engine is still starting, wait for `docker version` to show a server. Avoid resetting Docker or removing storage.
- If a port is busy, identify the process before stopping anything. The app and proxy use fixed ports 3000 and 8000. The site uses 4500. For a database conflict, choose a free loopback port in DB_PORT in .env, recreate the Compose service with the start command and restart the API. Keep the same volume.
- A missing or short secret, a non-simulation mode or an external provider stops API startup. Check local settings against .env.example (local.defaults in the ZIP). Do not publish diagnostics containing credentials. If credentials for an existing volume are lost, restore the original private .env before restarting.
- For 503 with PostgreSQL running, confirm health in Compose and run the explicit migration. For a 502 check the direct API URL and restart the API. The browser automatically checks again every 15 seconds while visible.

## Project 1.7 diesel controls

Run the existing migration and seed commands through `0013_diesel_review` before rebuilding. The demo includes 17 identities. Open the [control walkthrough](DIESEL_CONTROLS.md) for the independent hotel requester, sealed Yaba quotes, receipt counts and statement downloads.

The M7 baseline used 0014_buyer_plans. For the [M8 local rehearsal](M8.md), upgrade through 0017_rehearsal and rerun the seed before starting the API. Fresh database setup enables pgcrypto. For a pre-M8 installation, use the local database administrator to run `CREATE EXTENSION IF NOT EXISTS pgcrypto;` separately in litrava_demo and litrava_test before upgrading. Keep the existing session secret private and stable. Replacing it would break evidence decryption and signature checks. Use loopback only. Keep [M7 checks](M7.md) open for the physical devices. Rebuild the web application to update the service worker.

## Enterprise v2.1

After 0017, upgrade the local database to 0018_service_terms. Use the existing migration command with head. Restart the API, web application and website snapshot. Try [Pricing](http://127.0.0.1:4500/#pricing) and the [buyer walkthrough](M7.md). Only simulation is supported.

### ENT1 · Local monthly close

Upgrade through 0019_finance_close and 0020_enterprise_access using the local migration command, rebuild the workspace and restart the API. Use a fresh rollback session to avoid replacing fictional team grants. See the [rehearsal](ENT1.md).

### ENT2 · Operating controls

Apply the additive 0021_operating_evidence migration with the existing migration command. Rebuild the workspace and restart the API. See [operating controls](ENT2.md) for the synthetic walkthrough. No device, issuer, payment or other external integration is required.
