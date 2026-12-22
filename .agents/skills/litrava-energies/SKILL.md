---
name: litrava-energies
description: Build, design, or review the LitravaEnergies website and simulated fuel procurement PWA. Use for LitravaEnergies Double L branding, cinematic scrolling, buyer and supplier flows, assistant behaviour, project checks or delivery milestones. Limit work to the LitravaEnergies workspace.
---

# LitravaEnergies project workflow

## Find the right task

Locate the project folder containing AGENTS.md, BRAND.md, PRD.md and BUILD_PLAN.md. Resolve all paths below from that folder. If a different workspace is open, ask for the project files before editing. Read AGENTS.md, STATUS.md and any nearer instructions first. Preserve existing work. For a review, report findings without editing files. For a change, implement only the requested scope.

| Request | Start with | Deliver |
| --- | --- | --- |
| Logo, copy or interface | BRAND.md, brand/README.md, DESIGN_PROMPTS.md, docs/EXPERIENCE.md | Apply the approved artwork and the relevant prompt to the requested surface |
| Website or scrolling | website/AGENTS.md, website/design/REFERENCE.md, website/qa/CHECKS.md | Edit source in website/ and rebuild the offline preview |
| Product milestone | BUILD_PLAN.md, PRD.md, requirements.csv, docs/ARCHITECTURE.md and docs/TESTS.md | Implement the requested milestone, including its negative cases. For a request to continue, choose the first incomplete dependency. |
| Ask LitravaEnergies | docs/ASSISTANT.md, docs/WORKFLOWS.md and fixtures/assistant.json | Use approved fields and show sources, a form alternative and separate review before any simulated action |
| Existing checkout or new requirements | ABUJA_BUILD_PROMPTS.md, PRD.md and requirements.csv | Merge by ID. Preserve local geography, working code, test evidence and pending decisions. |
| Private accounts and audit | docs/ENTERPRISE.md and fixtures/enterprise.json | Check both invitation directions, permitted sites and separate reconciliation evidence. |
| Gas or Abuja study | docs/GAS.md, docs/ABUJA.md and research/README.md | Keep research isolated from discovery, introductions, trading, exports and AI. Use only synthetic examples. |
| Future products | docs/EXPANSION.md and fixtures/expansion.json | Keep fleet reporting labelled planned and aviation labelled research. Isolate mockups from active ordering. |

## Design with the approved identity

Use the exact Double L artwork in brand/logos. Choose horizontal-lime.svg on deep navy and horizontal-navy.svg on paper. Use the supplied app icons for the PWA. Reuse brand/tokens.css and brand/fonts.css. Keep generated copies in website/brand aligned with the masters. Never redraw the mark or retype its wordmark.

Keep the unbranded diesel tanker at a terminal, spherical LPG vessel, city road and jet intake on one reversible native scroll journey. Retain chapter buttons and a reduced-motion path. Check narrow portrait and landscape layouts, keyboard focus, zoom and primary touch areas of at least 44 px. Keep pricing and approval screens still. Use Nigerian English, litres, naira and WAT.

## Keep the marketplace boundaries clear

Phase 1 targets Lagos State, Nigeria. Phase 2 covers Abuja and Port Harcourt. Phase 3 covers other commercially viable Nigerian cities. Each market requires independent local validation. No phase grants permission to trade. Read docs/COVERAGE.md for geography work. Keep named examples such as the Lekki hotel. Require verified coverage, operational eligibility and capacity at each delivery site. Test overlapping areas, unsupported pins and different charges. Keep mock figures separate from real evidence.

Use fictional records and local simulation. Follow PRD sections 46 and 47. Keep live orders, outbound messages, real payments, model calls and deployment disabled. Design changes alone never start an engineering milestone. Independent suppliers sell, invoice and arrange delivery. Buyers pay their supplier directly. LitravaEnergies neither operates a fleet nor extends credit.

Respect existing supplier terms, eligibility, site permissions and bid privacy. Enforce permissions and pricing on the server in the application. Rank eligible offers by delivered total and explain exclusions. Keep quote selection, payment reporting and supplier confirmation distinct. Treat short deliveries and card anomalies as evidence for review.

Read docs/SERVICES.md and the diesel, gas, fleet and aviation plans for the four Explore menus. Keep the Private network and Gas roadmap examples in secondary panels. Keep the interactive examples fictional. Follow ZN01–04 for coverage. The longer-term solar direction is documentation only pending a separate founder brief.

## Verify and hand off

1. Run commands from the project root. After approved brand changes run `python tools/sync_brand.py`. For website-only edits run `python website/tools/portable.py`. Edit source files and keep generated exports reproducible.
2. Run `python tools/verify_kit.py` and `python tools/verify_brand.py`. Run the relevant application checks documented in README.md when application code exists. The kit includes enterprise, gas and Abuja fixture checks. Distinguish these from application tests.
3. For quote work, compare against fixtures/hotel.json. At 600 L by 3 pm WAT, B totals ₦766,000, A totals ₦771,000 and C arrives late. A 570 L receipt leaves 30 L for review. Exercise a no-eligible-offer case as well.
4. For visual changes, inspect the changed surface on small and large screens when available. Report any untested browsers or devices. For implementation work, record evidence in STATUS.md. Keep release and requirement statuses unchanged without supporting evidence.
5. Summarise what changed, how to inspect it, tests run and remaining limitations. Stop at the requested scope.

## Gas website checks

Use GAS_DROPDOWN_PROMPT.md and docs/GAS_MARKETPLACE.md for the static previews. Only Compare Energy Costs works from the Gas list. Keep all commercial roles inactive and preview actions fictional. Use the local scripts in website/README.md. Do not infer GAS0–4 completion from a website test.

## Enterprise upgrade

All supplier participation and basic buying are free at launch. Never post, accrue or simulate a supplier liability, even for a new introduction, dispute closure, repeat order or historic approval. Preserve freight, tax, private terms and direct supplier settlement. Only buyer organisations can choose Business, Enterprise or contracted Enterprise Plus software. Keep onboarding, training and integrations separate. No live billing, public paid amount, paid ranking or guaranteed savings.

Lead with “Cut fuel costs. Stay in control.” Use Estimate savings and Explore Enterprise alongside diesel quote access. Retain the six menus, cinematic chapters and Coming Soon labels. Follow docs/WEBSITE_AND_PROFILE.md and docs/SAVINGS.md. Keep the estimator local and ephemeral. Run node tools/verify_savings.cjs and node tools/test_savings.mjs.

Check W01–10 in docs/M7.md. Treat LESV and LEEN as gated. Test revoked grants, old approval flags and scoped retries.

### Pricing and access · v2.1

PRD v0.23 and LEPA01–12 govern pricing. Show Free at ₦0, Business and Enterprise with Request pricing, and Enterprise Plus with Custom pricing. Keep interview figures internal. Confirmed premium terms end immediately at the exclusive UTC end. Recheck protected reads, writes, AI, jobs and reconnects. Preserve fuel agreements, ordinary orders, history, disputes and free supplier access. No live trials, payments or messages.
