# Project v1.4.1 integration · 14 December 2026

The supplied kit spans several revisions since the previous local baseline. The current product specification is [PRD v0.17.1](../PRD.md), with 208 items in the [tracker](../requirements.csv). See [the verification log](../STATUS.md) and [decisions](DECISIONS.md). The original ZIP was left unchanged. The existing M0 database, migrations, approvals, local development settings, Double L artwork and scroll engine were preserved.

## Try the changes

1. Open the [website](http://127.0.0.1:4500/) or [offline file](../website/LitravaEnergies_Preview.html). Use **Explore Diesel** and **Compare sample quotes** at 600 L by 3 pm. Switch from the hotel in Lekki to Ikeja and Yaba. Epe is paused in this example and Badagry has no eligible offers. **Reset example** returns to the hotel.
2. Check a 570 L delivery against a 600 L order. In the generator example, remove reliable readings to hide the forecast. Under **Explore Fleet**, change the detour and stock assumptions. Under **Explore Aviation**, compare the sample offers before and after the deferred payment charge.
3. In the [simulation](http://127.0.0.1:3000/), enter a fictional site name. Use **Use a test pin instead** with latitude 6.505, longitude 3.365, 600 L prepaid and a three-hour window. **Check coverage** shows why conflicting fees prevent a quote. Switch to 6.51, 3.38 and check again for the Yaba comparison.

The five marketing scenarios and the application's 21 configured areas use separate fictional data. Neither authorises physical operations. Solar remains a long-term direction without website content, implementation or a scheduled milestone.

## Coverage evidence

The previous GEO01 check remains reproducible in `apps/api/tests/test_foundation.py::test_catalogue_and_cross_zone_comparisons`. ZN01–03 have partial preview coverage. This includes the overlap and boundary tests, mixed pricing checks and browser site switch. Independent verification and private quote workflows are still pending. ZN04 remains planned. See the [geographical design](COVERAGE.md) for location-specific limits and the [earlier revision](GEOGRAPHY_CHANGES.md) for history.

## Files changed

54 source, documentation, contract, test and review files, including the regenerated offline export. The disposable site build, dependencies, local backup and Next build cache are excluded.

- `.agents/skills/litrava-energies/SKILL.md`
- `.gitignore`
- `AGENTS.md`
- `BRAND.md`
- `BUILD_PLAN.md`
- `BUILD_PROMPTS.md`
- `DESIGN_PROMPTS.md`
- `LitravaEnergies_Brand_Guide.pdf`
- `PRD.md`
- `README.md`
- `SKILL.md`
- `STATUS.md`
- `apps/api/app/coverage.py`
- `apps/api/tests/test_foundation.py`
- `apps/web/components/coverage.tsx`
- `apps/web/lib/api.d.ts`
- `apps/web/tests/pilot.spec.ts`
- `contracts/openapi.json`
- `docs/API.md`
- `docs/ASSISTANT.md`
- `docs/AVIATION.md`
- `docs/COVERAGE.md`
- `docs/DATA_MODEL.md`
- `docs/DECISIONS.md`
- `docs/DIESEL.md`
- `docs/EXPANSION.md`
- `docs/FLEET.md`
- `docs/GEOGRAPHY_CHANGES.md`
- `docs/OPERATIONS.md`
- `docs/PILOT_CHECKLIST.md`
- `docs/PROJECT_1_4_1.md`
- `docs/SERVICES.md`
- `docs/TESTS.md`
- `docs/WORKFLOWS.md`
- `fixtures/README.md`
- `fixtures/coverage.json`
- `fixtures/expansion.json`
- `fixtures/operations.json`
- `requirements.csv`
- `tools/test_preview.mjs`
- `tools/test_site.py`
- `tools/verify_brand.py`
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
- `website/style.css`
