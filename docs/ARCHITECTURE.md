# Local architecture

Use one repository. Two processes plus a local database are sufficient. PRD §15 suggests the stack. Keep the UI and domain service separate so the same checks govern forms, chat and workers.

| Path to create in M0 | Responsibility |
| --- | --- |
| apps/web | Next.js App Router, React, strict TypeScript, Tailwind and accessible shadcn/ui components. npm workspace. A same-origin server proxy forwards /api/v1 to FastAPI on loopback. |
| apps/api/app | Python FastAPI. HTTP routers call application services. Use Pydantic input/output models, SQLAlchemy, Alembic, PostgreSQL with PostGIS service zones. |
| apps/api/app/domain | Pure rules for eligibility, contracts, fees, amounts, approvals, states and assistant tool policies. No framework imports. |
| apps/api/app/adapters | Session, time, database, private file storage, local outbox and deterministic assistant implementations. No external provider in demo. |
| apps/api/tests and apps/web/tests | pytest integration tests with a separate PostGIS database, UI component tests, Playwright browser flows. |
| compose.yaml | Local PostGIS only. Pin the tested image, bind ports to loopback, health check and a named development volume. Never target an existing shared database. |

## M0 developer commands to implement

Supply root npm scripts named dev:web, lint, typecheck, test:web, test:e2e and build. Create an API dependency lock with exact install instructions, including Windows and macOS/Linux shell examples. From apps/api with the venv active, support `python -m alembic upgrade head`, `python -m app.seed`, `python -m pytest`, `python -m ruff check .` and `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`. Set explicit repository-root env discovery for API/Compose. Keep browser-exposed settings free of secrets. Document compatible versions, Playwright browser installation, port conflicts and health URLs. These are requested interfaces, not preinstalled commands.

Local setup order after implementation: create ignored environment values, install locked dependencies, start database, migrate, seed, start API and web in separate terminals, visit the URL printed by dev:web. No schema creation on app startup. Use a non-owner API role and a separate migration role. Test setup must assert a dedicated disposable database before resetting anything. Stop services without deleting persistent volumes.

## Geographic configuration

Read [Coverage](COVERAGE.md). The same-origin proxy exposes the synthetic catalogue and a read-only POST comparison alongside status endpoints. Preview records never grant access to user or organisation data. The browser retains temporary site labels and sends only the chosen sample ID or a fictional pin plus comparison criteria. No geocoder, analytics or dispatch provider is used.

## Request lifecycle

1. API assigns a correlation ID. Validate session, CSRF for mutations, input sizes, schema and organisation context. Authorisation and eligibility use the current database, never stale UI data.
2. Per aggregate, lock the affected rows in a stable order. Re-evaluate policy and versions inside the transaction. Run the domain transition. Persist state, audit, idempotency result and outbox together. Roll back on failure.
3. Respond with role-specific projections, server time and current versions. Use no-store on private pages and JSON. Never serialize database objects wholesale.
4. A local worker claims due outbox entries atomically. Deduplicate event IDs. Recheck current policy and recipient permissions before any notification. Retry with bounded backoff, quarantine failures, provide a staff view. Retries never re-run awards or charges.
5. Authenticated WebSocket events carry record IDs and versions only. Check origin and membership on subscription and delivery. Re-fetch authorised views after reconnect. Fall back to conditional polling if necessary.

## Service boundaries

Identity → eligibility → relationships → procurement → bookings → fulfilment evidence → reconciliation. Cases can reference several records. Assistant, reports and operations depend on these services without direct table writes. Use an injected clock, provider interfaces and a deterministic fixture clock. Jobs and migrations do not gain customer privileges. Split services only after measuring demand.

## Project 1.7 · Scope and controls

Separate trading, enterprise evidence and consented research stores. Identity and active grants are checked on each request and worker execution. Use a transactional outbox and idempotency keys. Invalidate cached grants and queued exports on withdrawal. Never join research IDs to lead lists. Preserve the integer-litre diesel interface.

## M7

All supplier participation and basic buying are free at launch. Never post, accrue or simulate a supplier liability, even for a new introduction, dispute closure, repeat order or historic approval. Preserve freight, tax, private terms and direct supplier settlement. Only buyer organisations can choose Business, Enterprise or contracted Enterprise Plus software. Keep onboarding, training and integrations separate. No live billing, public paid amount, paid ranking or guaranteed savings.

See [controls](ARCHITECTURE_AND_CONTROLS.md), [implementation and limits](M7.md) and [savings measurement](SAVINGS.md).

### Pricing and access · v2.1

PRD v0.23 and LEPA01–12 govern pricing. Show Free at ₦0, Business and Enterprise with Request pricing, and Enterprise Plus with Custom pricing. Keep interview figures internal. Confirmed premium terms end immediately at the exclusive UTC end. Recheck protected reads, writes, AI, jobs and reconnects. Preserve fuel agreements, ordinary orders, history, disputes and free supplier access. No live trials, payments or messages.
