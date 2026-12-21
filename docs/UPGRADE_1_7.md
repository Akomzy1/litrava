# Project 1.7 reconciliation

16 December 2026 · [PRD 0.20](../PRD.md) · [Requirements](../requirements.csv) · [Local evidence](../STATUS.md)

The supplied v1.7 archive was reconciled with the working simulation through M6. All 154 archive paths are represented. The [upgrade instructions](../ABUJA_BUILD_PROMPTS.md) set the boundary for this merge. The independent Abuja brief and industry review had different PDF bytes but matched the archive copies in extracted text and rendered pages. The standalone prompt matched byte for byte. Original downloads remain unchanged.

## After the merge

The [diesel controls review](DIESEL_CONTROLS.md) covers all 20 M1–M5 additions. The current [tracker](../requirements.csv) distinguishes local verification from partial coverage. Counts and file inventories below describe the original archive merge.

## Requirement decisions at merge time

All 209 earlier IDs retain their description, section, milestone, status and test reference. No ID or milestone conflicts were found. For 87 differing statuses, the existing 66 verified and 21 in-progress entries take precedence over the starter tracker. EN04 was already present. CH09 still needs a production retention and deletion policy. The merged tracker contains 268 rows across 48 PRD sections, including 42 planned and 139 deferred.

The 59 additional rows retain the archive statuses. A passing fixture check or public example does not verify an application requirement. The follow-up review covered these 20 additions.

| Stage | New requirements | What to review |
| --- | --- | --- |
| M1 | EN01 | Organisation and site boundaries |
| M2 | PN01–04, PN06, PN09 | Invitations in both directions, private defaults, simultaneous acceptance, origin, negotiated terms and disconnection |
| M3 | PN05, EN03 | Buyer choice and sealed sourcing |
| M4 | AU01–02, EN02 | Authority, independent receipts and separation of duties |
| M5 | PN07–08, AU03–08 | Outside records, free participation, four-way matching, partial events, case ownership, adjustments, statements and evidence |

EN05 is planned for M8. The other 38 additions are deferred across E1–2, GAS0–4 and AB0–2. No milestone was advanced. Earlier test evidence covers the features actually exercised when it was collected.

## Scope retained

- The repository keeps its native Windows startup, database configuration, migrations, application, generated API contract, installed tools, VS Code tasks and existing role and coverage fixtures. The package’s M0 starter status and unimplemented application instructions do not apply to this checkout.
- The Markdown PRD retains the more specific local ZN02, ZN03, S02, M07, RG08 and geographic rules. The supplied Word and PDF snapshots remain intact. Lagos State prepaid diesel comes first, subject to site checks. Bulk LPG for refilling plants is the next proposed study. Fleet reporting follows the LPG decision.
- The [Abuja material](ABUJA.md) is a supplied research proposal. Its infrastructure statements have not been independently verified in this merge. No supply, site entitlement, customer commitments or partnership can be inferred. Kaduna and Kano remain unserved. Blank [study templates](../research/README.md) stay outside supplier search, chat, reports, the public website and live operations.
- The three-chapter site retains the local tanker video, motion controls, login-free demos and offline poster fallback. Open [the local preview](http://127.0.0.1:4500/) or [the portable copy](../website/LitravaEnergies_Preview.html). Choose **The platform → Private network → Review an invoice** or **The platform → Gas roadmap → Compare energy costs**. Change the example and try the missing-reading case. No research data is needed.

## Files changed by this upgrade

The lists use the working tree immediately after M6 as the baseline. They exclude generated build and test output in ignored directories.

### Added

- `ABUJA_BUILD_PROMPTS.md`
- `GAS_BUILD_PROMPTS.md`
- `customer/LitravaEnergies_Profile_v4.pdf`
- `customer/LitravaEnergies_Profile_v4_Booklet.pdf`
- `customer/LitravaEnergies_Profile_v4_Copy.docx`
- `customer/LitravaEnergies_Profile_v4_Press.pdf`
- `customer/PRINT.md`
- `docs/ABUJA.md`
- `docs/GAS.md`
- `docs/INDUSTRY_REVIEW.md`
- `docs/LitravaEnergies_Abuja_90_Day_Plan.docx`
- `docs/LitravaEnergies_Abuja_90_Day_Plan.pdf`
- `docs/LitravaEnergies_Enterprise_v1_7.docx`
- `docs/LitravaEnergies_Industry_Review_v5.docx`
- `docs/LitravaEnergies_Industry_Review_v5.pdf`
- `docs/LitravaEnergies_PRD_v0_20.docx`
- `docs/LitravaEnergies_PRD_v0_20.pdf`
- `docs/UPGRADE_1_7.md`
- `fixtures/abuja.json`
- `fixtures/enterprise.json`
- `fixtures/gas.json`
- `research/README.md`
- `research/consent.csv`
- `research/cost_comparison.csv`
- `research/decisions.csv`
- `research/demand.csv`
- `research/interviews.csv`
- `research/supply_evidence.csv`
- `tools/verify_abuja.py`
- `tools/verify_enterprise.py`
- `tools/verify_gas.py`

### Updated

- `.agents/skills/litrava-energies/SKILL.md`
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
- `docs/API.md`
- `docs/ARCHITECTURE.md`
- `docs/ASSISTANT.md`
- `docs/AVIATION.md`
- `docs/COVERAGE.md`
- `docs/DATA_MODEL.md`
- `docs/DECISIONS.md`
- `docs/DIESEL.md`
- `docs/EXPANSION.md`
- `docs/EXPERIENCE.md`
- `docs/FLEET.md`
- `docs/OPERATIONS.md`
- `docs/PILOT_CHECKLIST.md`
- `docs/RELEASE.md`
- `docs/SERVICES.md`
- `docs/TESTS.md`
- `docs/WORKFLOWS.md`
- `fixtures/README.md`
- `requirements.csv`
- `tools/test_preview.mjs`
- `tools/test_site.py`
- `tools/verify_kit.py`
- `website/BRIEF.md`
- `website/LitravaEnergies_Preview.html`
- `website/README.md`
- `website/demo.js`
- `website/qa/CHECKS.md`
