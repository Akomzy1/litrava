# Website upgrade 1.9.1

17 December 2026 · [Gas walkthrough](../website/README.md) · [Evidence](../STATUS.md)

## What changed

The existing marketing site remains a static bundle. The Next.js workspace and FastAPI service retain their existing boundaries. Open [the local website](http://127.0.0.1:4500/) with `python tools/preview_site.py` or open [the portable preview](../website/LitravaEnergies_Preview.html). Restart the local preview after edits to rebuild its in-memory snapshot.

- **1.8** adds the storage terminal photograph and Gas chapter to the reversible Diesel, Gas, Fleet and Aviation journey. Explore Gas presents six proposed services. The calculator compares equal kWh output using independent volume inputs. It excludes conversion, capital, financing and one-off connection costs.
- **1.9** adds buyer, supplier and five-plant examples. Private Network is the default. Alternatives require affirmative consent and permitted terms. Supplier access requires eligibility and discovery opt-in. The interface separates disputed quantities, payments and credits. Local interest notes use predefined selections. Copying is explicit. The site never submits or persists the draft.
- **1.9.1** shares four Gas entries across desktop and mobile. Find a Gas Supplier, Become a Gas Supplier and Manage My Gas Business are Coming Soon. Only Compare Energy Costs is actionable in that menu. The examples live under Explore Gas. The public Ask Litrava guide uses local prompts. There is no new AI service or authenticated Gas endpoint.

## Scope and evidence

The PRD v0.21 Markdown incorporates the local implementation context. The Word and PDF files are reference snapshots. [Gas](GAS.md), [marketplace rules](GAS_MARKETPLACE.md) and [Abuja research](ABUJA.md) describe future commercial controls and research. No supplier introduction, credit, registration, payment, fee, physical supply or pipeline connection is enabled. Independent suppliers would invoice buyers directly. Existing confirmed relationships remain exempt from matching fees.

All 268 previous requirement rows retain their local evidence. All 28 Gas requirements remain deferred. A SHA-256 comparison covers 95 existing files in the application and contracts directories together with the root package manifests and Compose configuration. Prior milestone records, uncommitted changes and migrations remain in place. See [diesel controls](DIESEL_CONTROLS.md) for the remaining pre-M7 review.

## Validation on Windows · 17 December 2026

| Check | Observed result |
| --- | --- |
| Portable export, static build, Python website suite | Regenerated the offline HTML, built 27 public files and passed all five tests. Public routes serve both new scripts and the terminal photograph. Private files stay outside the preview. |
| Node Gas checks | Passed menu, calculator, evidence, consent, supplier access, inventory and statement checks. The first browser run exposed a missing target in the rendered plant summary. The corrected test now checks all five displayed targets, pending supply and both sides of a transfer. |
| Energy examples | At ₦700/SCM the fictional monthly difference is ₦17m lower for gas. At ₦1,125 costs are equal. At ₦1,200 gas is ₦3m higher. Missing and invalid measurements suppress output. |
| Procurement and invoice examples | The five gaps total 20,000 kg, with a 1.5-day review in Ikeja. The 350 kg difference is held for review at ₦350,000. CN-20 applies once. |
| API and database | 142 of 148 passed on the first full run. Six failed with local database timeouts or storage errors. A focused rerun covering the failures passed all eight selected tests. These are separate runs. |
| Engineering checks | Ruff, Biome, TypeScript, three web unit tests and OpenAPI schema comparison passed. |
| Template and asset checks | Resolved local targets in 34 templates and 20 guided responses including the twelve Gas questions. |
| Chrome Gas suite | Passed at 320 × 568, 360 × 640, 390 × 844, 568 × 320, 820 × 1180, 1280 × 800 and 1440 × 900 after removing a negative margin on the menu. Checked chapter order, reverse scroll, reduced motion, keyboard, touch, Escape, focus return, all four menu entries, calculator errors, reset, Ask and horizontal fit. No missing images, unexpected requests, cookies or local/session storage entries were observed. |
| Detailed role walkthroughs | 390 and 1440 widths passed purchasing modes, exclusivity, consent reset, supplier qualification, branch logistics, discrepancies, one-time credit and note clearing. Clipboard access remains subject to browser permission. |
| Project and brand | Verified 48 PRD sections, 280 unique IDs, local links, synchronised skill copies, fixtures, 10 logo pairs, 4 PWA icon sizes and 8 solid colour contrast pairs. |
| Existing website regression | No bounds errors at 11 sizes. Forward and reverse scrolling, static fallback, local film scrubbing and portable examples at widths 1366, 390 and 320 passed. Included diesel quotations, Fleet and Aviation calculations and private invitation examples. |
| Application | Next.js production build generated the local bundle. Website, workspace and API readiness returned HTTP 200. Connected status showed API available and database ready at 360 and 1440. All ten Playwright tests passed, including outage handling, site selection, login, separate sessions, permissions, second code and expired credentials on both mobile and desktop. |

These are simulated viewports in local desktop Chrome. Physical devices, other browser engines, assistive technology and actual clipboard transfer have not been certified.

## Desktop and mobile screenshots

| Desktop · 1440 × 900 | Mobile · 390 × 844 |
| --- | --- |
| [Chapter](website-review/1440-gas.png) | [Chapter](website-review/390-gas.png) |
| [Dropdown](website-review/1440-menu.png) | [Expanded menu](website-review/390-menu.png) |
| [Calculator](website-review/1440-costs.png) | [Explore Gas](website-review/390-choices.png) |

## File list

Compared to the local working tree when this upgrade began. Generated build folders and temporary test output are excluded.

### Modified · 38

- `.agents/skills/litrava-energies/SKILL.md`
- `ABUJA_BUILD_PROMPTS.md`
- `AGENTS.md`
- `BRAND.md`
- `BUILD_PLAN.md`
- `BUILD_PROMPTS.md`
- `DESIGN_PROMPTS.md`
- `GAS_BUILD_PROMPTS.md`
- `PRD.md`
- `README.md`
- `SKILL.md`
- `START_HERE.md`
- `STATUS.md`
- `docs/ABUJA.md`
- `docs/ASSISTANT.md`
- `docs/DECISIONS.md`
- `docs/ENTERPRISE.md`
- `docs/EXPERIENCE.md`
- `docs/GAS.md`
- `docs/SERVICES.md`
- `docs/TESTS.md`
- `docs/WORKFLOWS.md`
- `requirements.csv`
- `tools/build_site.py`
- `tools/test_preview.mjs`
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
- `website/story.js`
- `website/style.css`
- `website/tools/portable.py`

### Created · 18

- `GAS_BUYER_SUPPLIER_PROMPT.md`
- `GAS_DROPDOWN_PROMPT.md`
- `GAS_WEBSITE_PROMPT.md`
- `docs/GAS_MARKETPLACE.md`
- `docs/LitravaEnergies_PRD_v0_21.docx`
- `docs/LitravaEnergies_PRD_v0_21.pdf`
- `docs/UPGRADE_1_9_1.md`
- `docs/website-review/1440-costs.png`
- `docs/website-review/1440-gas.png`
- `docs/website-review/1440-menu.png`
- `docs/website-review/390-choices.png`
- `docs/website-review/390-gas.png`
- `docs/website-review/390-menu.png`
- `tools/test_gas_site.mjs`
- `tools/verify_gas_site.cjs`
- `website/assets/gas.webp`
- `website/energy.js`
- `website/gas.js`
