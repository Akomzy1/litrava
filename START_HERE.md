# Prompts for VS Code

Open this folder as the workspace. [How Codex reads project instructions](https://developers.openai.com/codex/guides/agents-md/). Start a new conversation after changing the instructions. Use one prompt at a time.

This checkout already includes SITE and the local M0–M6 simulation. Read [status](STATUS.md), [v1.7 reconciliation](docs/UPGRADE_1_7.md) and [local startup](docs/LOCAL.md) first. Use the [upgrade prompt](ABUJA_BUILD_PROMPTS.md) for an older checkout. The [LPG prompts](GAS_BUILD_PROMPTS.md) and [Abuja study](docs/ABUJA.md) require separate selection.

For a new website, app server and local database, start with **First build** in [BUILD_PROMPTS.md](BUILD_PROMPTS.md). Use **SITE** there for just the marketing website. The M0 prompt below is an alternative for the application alone.

For brand, interface or website design work, use [the design prompts](DESIGN_PROMPTS.md) and [the approved identity](BRAND.md). The engineering kickoff below starts the procurement application.

For a quick review before development, open [the project workflow](SKILL.md) and use the following prompt.

```text
Use $litrava-energies to review project readiness and identify the next planned milestone. Do not modify files.
```

## Market scope

Phase 1 targets Lagos State, Nigeria. Phase 2 covers Abuja and Port Harcourt. Phase 3 covers other commercially viable Nigerian cities. Each market requires independent local validation. No phase grants permission to trade. See [coverage and sample locations](docs/COVERAGE.md). Keep all launch and supplier checks in simulation.

## Application only · Short M0 kickoff

```text
Build milestone M0 of LitravaEnergies now. Work in this project root. Read AGENTS.md, BRAND.md, README.md, STATUS.md, BUILD_PLAN.md, the relevant PRD sections and docs/ARCHITECTURE.md and docs/RELEASE.md. Inspect the environment and preserve existing work. Run the kit check. Give a short plan and then implement the working foundation, not just another plan. Create the web app, API, local database setup, isolated demo data, tests and exact run instructions specified for M0. Use local simulation only. No cloud, outgoing messages, live suppliers, production credentials or payment services. Run available checks, fix failures and show me how to open and test the demo. Record evidence and blockers in STATUS.md. Stop after M0. Do not commit or push.
```

## Continue after reviewing the result

```text
Read AGENTS.md, STATUS.md and BUILD_PLAN.md. If the last milestone has unresolved acceptance criteria, finish and test them first. Otherwise implement exactly the next unfinished M milestone, using the referenced PRD requirements, contracts, sample data and tests. Work through the UI, API, persistence and negative cases. Demonstrate the result, update evidence and requirement coverage, then stop. Do not advance to a live deployment or expansion product.
```

## Review before accepting work

```text
Review the current changes against the selected milestone and relevant PRD IDs. Check access boundaries between two organisations, supplier bid privacy, stale approvals, fee gating, chat authority, offline behaviour and the no-fleet rule where applicable. Run the actual tests. Report concrete defects by severity, file and line, reproduction and missing tests. Distinguish failures from checks that could not run. Do not edit files in this review.
```

## Recover from a blocked build

```text
Read the last failure in STATUS.md. Reproduce it locally, identify the smallest safe fix, implement it and rerun the relevant checks. If infrastructure is missing, finish independent work and document exact remaining prerequisites. Do not replace persistence or access checks with passing mocks to claim completion.
```

## Later product work

After a milestone decision, specify one named expansion track from docs/EXPANSION.md, its permitted data and test goal. Ask for a simulated implementation only. A completed demo never authorises a production launch.

## v1.9.1 · Four website chapters

Open [the local site](http://127.0.0.1:4500/) or the [portable preview](website/LitravaEnergies_Preview.html). Choose Gas in the desktop header or expand Gas in the mobile menu. **Compare Energy Costs** works locally without signing in. The three Coming Soon rows have no actions. Use chapter 02 and **Explore Gas** for fictional buyer, supplier and five-branch exercises.

The [Gas specification](docs/GAS_MARKETPLACE.md) and [upgrade guide](GAS_WEBSITE_PROMPT.md) cover GS01–28. Application stages GAS0–4 remain deferred. The [local upgrade record](docs/UPGRADE_1_9_1.md) lists files, checks and limits. Keep the separate application and the v1.7 evidence intact.

## Current scope · v2.0

All supplier participation and basic buying are free at launch. Never post, accrue or simulate a supplier liability, even for a new introduction, dispute closure, repeat order or historic approval. Preserve freight, tax, private terms and direct supplier settlement. Only buyer organisations can choose Business, Enterprise or contracted Enterprise Plus software. Keep onboarding, training and integrations separate. No live billing, public price, paid ranking or guaranteed savings. Start with [the M7 rehearsal](docs/M7.md).
