# Lagos State revision · 14 December 2026

**Market decision.** Phase 1 targets Lagos State, Nigeria. Phase 2 covers Abuja and Port Harcourt. Phase 3 covers other commercially viable Nigerian cities. Each market requires independent local validation. No phase grants permission to trade. Service remains simulated. The [coverage guide](COVERAGE.md) explains how to test each area, configure fictional supplier rules and separate availability from release permission. See [validation results](../STATUS.md) for the handoff.

**What changed.** Product scope, delivery plans, prompts and operating guidance now distinguish market access from service eligibility. Two additive migrations preserve the legacy sites and introduce the preview catalogue, PostGIS comparisons and illustrative commercial terms. The buyer view accepts multiple session-only site labels and fictional pins. The marketing site, portable preview and review screenshots have been refreshed with the same visual identity and motion.

**What remains.** No authoritative boundary import, geocoding, real supplier verification, customer accounts, operational zone dashboard or live ordering was added. Suppliers can stage rule changes through a local configuration tool. A self-service portal needs the later membership and approval controls. The administrative workflow originally tracked as GEO05 is now ZN04. See the [v1.4.1 integration](PROJECT_1_4_1.md) for the latest coverage rules. Independent parties retain all physical and payment responsibilities.

## Files in this revision

These paths are relative to the project root. The baseline repository had no committed tree. This inventory excludes generated build caches, secrets, the private database and local test outputs.

### Strategy, workflow and configuration

- `.agents/skills/litrava-energies/SKILL.md`
- `.gitignore`
- `AGENTS.md`
- `BRAND.md`
- `BUILD_PLAN.md`
- `BUILD_PROMPTS.md`
- `DESIGN_PROMPTS.md`
- `PRD.md`
- `README.md`
- `SKILL.md`
- `START_HERE.md`
- `STATUS.md`
- `requirements.csv`

### Documentation and examples

- `contracts/README.md`
- `contracts/openapi.json`
- `docs/API.md`
- `docs/ARCHITECTURE.md`
- `docs/ASSISTANT.md`
- `docs/COVERAGE.md`
- `docs/DATA_MODEL.md`
- `docs/DECISIONS.md`
- `docs/EXPANSION.md`
- `docs/EXPERIENCE.md`
- `docs/GEOGRAPHY_CHANGES.md`
- `docs/LOCAL.md`
- `docs/OPERATIONS.md`
- `docs/PILOT_CHECKLIST.md`
- `docs/RELEASE.md`
- `docs/TESTS.md`
- `docs/WORKFLOWS.md`
- `fixtures/README.md`
- `fixtures/lagos.json`
- `fixtures/supplier-rules.json`

### Application and migrations

- `apps/api/app/coverage.py`
- `apps/api/app/coverage_config.py`
- `apps/api/app/db.py`
- `apps/api/app/main.py`
- `apps/api/app/seed.py`
- `apps/api/migrations/versions/0002_coverage.py`
- `apps/api/migrations/versions/0003_demo_terms.py`
- `apps/api/tests/test_foundation.py`
- `apps/web/app/api/v1/coverage/route.ts`
- `apps/web/app/globals.css`
- `apps/web/app/layout.tsx`
- `apps/web/app/page.tsx`
- `apps/web/components/coverage.tsx`
- `apps/web/lib/api.d.ts`
- `apps/web/playwright.config.ts`
- `apps/web/tests/pilot.spec.ts`

### Marketing, offline export and checks

- `scrollcraft/builds/litrava/BRIEF.md`
- `tools/check_stack.mjs`
- `tools/test_site.py`
- `tools/verify_kit.py`
- `website/AGENTS.md`
- `website/BRIEF.md`
- `website/LitravaEnergies_Preview.html`
- `website/README.md`
- `website/demo.js`
- `website/design/REFERENCE.md`
- `website/index.html`
- `website/qa/CHECKS.md`
- `website/qa/desktop.jpg`
- `website/qa/mobile.jpg`

## Remaining Lekki references

The hotel in the PRD, quote fixtures and comparison demo remains a single worked example. The legacy database record and its synthetic sites are preserved. The brand PDF uses Lekki in the 600 L example. The bridge is a visual landmark. The new catalogue includes Lekki and Ibeju-Lekki alongside the other areas. No API route, matching predicate or location selector restricts the launch to Lekki.
