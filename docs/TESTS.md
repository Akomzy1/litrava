# Acceptance and demonstration

Use synthetic users in independent browser contexts. Freeze the test clock using an injected dependency, never a public endpoint. Values in fixtures are contract examples. Build real application tests against the actual API, database and browser. A passed kit check proves only internal consistency of the pack.

## Founder walkthrough

1. Load the hotel buyer, confirm the simulation banner and choose Lekki Phase 1. Invite supplier A through the local sink, complete its consent and verification in another session and confirm a prepaid, non-exclusive relationship. Ensure there is no matching charge for any supplier.
2. Ask for 600 L by 3 pm WAT. Review a hybrid audience containing A, B and C. As separate suppliers enter their fixture offers. Check exact address is hidden before booking. Attempt to see a rival offer and expect denial.
3. Confirm the recommendation and expiry. B at ₦766,000 beats A by ₦5,000. C is late. Change the price, verify the old review fails, then reset to the agreed offer. Submit two simultaneous approvals. Exactly one pending booking exists. As B reconfirm within five minutes.
4. Buyer reports payment. Attempt departure before confirmation and expect rejection. Supplier finance confirms the payment. The supplier assigns a driver. Operations cannot do so. Record dispatch and 570 L with evidence. The recipient reports a discrepancy. Expect an open 30 L case, no matching liability while disputed, a review owner and no automatic refund.
5. Simulate the agreed remedy. Recheck invoice, alerts, history and absence of supplier postings. Replay the original commands without duplicating financial entries. Try the flow again under a different tenant and expect no access. Sign out and inspect the offline shell for retained information.
6. Reset only isolated test fixtures. As a new household ask for suggestions and see candidate reasons without outreach. As supplier finance reconcile the separate historical invoice fixture. Show where the founder can retrieve a pilot scorecard labelled simulation.

## Geographic checks

Use [the Lagos matrix](COVERAGE.md) before the historical hotel workflow. Check catalogue membership, unauthorised markets, boundary points, radii, suspended zones, overlapping areas, multiple sites, incumbent restrictions, capacity, differing fees and times, incomplete evidence and unmet payment requirements. Never count synthetic offers as live. Run the API tests with the dedicated database and the browser suite at both widths.

## Regression matrix

| Scope | Minimum automated proof |
| --- | --- |
| M0 | App and DB health independent, seed twice, no live config, no external adapter, bad setup fails clearly |
| M1 | Challenge replay, revoked session, cross-org site ID and file access, supplier expiry and permissions on staff tools |
| M2 | Seven-day invitation boundary, revoked or replaced token, duplicate invite, disconnect, exclusivity conflict, unconfirmed Net 30, new terms version, restricted contract access |
| M3 | Compare fixtures, out-of-zone request, equal price tie, expiry instant, missing charge, no offers, one offer, changed mode, first-time plan with missing budget units |
| M4 | Concurrent approvals, exact five-minute timeout, repeated confirmation, cancellation after booking, fresh backup consent, driver scope, no acceptance by silence |
| M5 | Unverified payment, disputed portion, duplicate allocation, credit note, settlement, duplicate historical invoice, reminders stopped, denied export, old approvals cannot enable supplier charges |
| M6 | AI01–06 and CT01–08. Use 50+ labelled samples with ≥95% exact extraction on unambiguous requests, zero invented offers, leaks or unauthorised actions |
| M7 | W01–10. No offline submissions, dropped response lookup, changed session, invalidated service worker cache, web push declined, fallback delivery deduplication |
| M8 | RG01–09. Missing, pending, expired and narrower restoration decisions. Demo/live isolation across routes, WebSocket, jobs and exports. Backup recovery |
| M9 | Run walkthrough on clean setup and review every unverified ID. Report test evidence and separate code readiness from business permission |

## Devices and evidence

Test 360 px, tablet and desktop. Android Chrome and iPhone Safari browser and installed modes, desktop Chrome and Edge. Record versions, viewport, connection settings and real-device vs emulation. On simulated 1.5 Mbps and 150 ms latency target usable request and comparison screens within three seconds in 95 of 100 loads. Test focus, zoom, keyboard-only, accessible errors and screen reader labels. Missing physical device coverage is a recorded gap.

No release recommendation with a data leak, duplicate order or charge, unauthorised action, false payment, accidental external send, invented supplier or unsafe offline retention. Link each verified ID to its real test path and name. Retain only redacted synthetic screenshots and logs.

## Version 1.3 additions

Use [coverage cases](../fixtures/coverage.json) for ZN01–04. Run tests for permission changes between shortlist and award, multiple sites, overlap, contradictory tariffs, expired terms, unavailable coverage and aggregate-only staff demand views. Keep the original Lekki hotel case intact.

For [aviation](AVIATION.md), separate the 20-invoice study from procurement tests. Verify ticket deduplication, source references, unallocated costs, approval thresholds, reminders, repeated exports, expired availability, private rates, quote revisions, missing conversion inputs, partial credits and multi-airport access revocation. Reject requests for real trading or finance. The fixture checks verify arithmetic only.

## Project 1.4 · Optional G1, F1, F2 and F3 checks

Use [operations examples](../fixtures/operations.json) for arithmetic. Also test the following in the relevant implementation. The browser examples do not prove application behaviour.

- G1 — Missing or stale telemetry hides the forecast. Zero runtime and zero output suppress the affected ratios. Recheck commitments after budget changes, isolate prices by tenant and reconfirm group-window changes with each buyer.
- F1 — Import a card statement twice, change the assigned driver later and reconcile a reversal. Verify one historical transaction, the correct original driver and one correction. Suppress unreliable fuel-use estimates.
- F2 — Compare pump prices with and without detours. Invalidate stale stock. Assess a charge with no telemetry, unchanged tank and corroborated increase. Prove a location or card charge alone never triggers a finding or punishment.
- F3 — Test employee claim duplication, changing permissions, closed accounting periods, export retries, service interval changes, incomparable routes, alert opt-out and an assistant with no spending authority.

## M1 rehearsal

See the [role directory](M1.md). The suite in apps/api/tests/test_access.py uses the restricted application role on the isolated database. HTTP flows use nested transactions with a rollback after each test. Tests cover challenge binding and replay, attempt limits, logout, idle expiry, session rotation, cross-company site and evidence denial, invitations, immediate revocation, role changes, command replay, stale versions, reviewer MFA, expiry, suspension and independent territorial permits. The clearance matrix checks each activity scope field, both sign-offs, missing evidence and review boundaries.

The Playwright suite in apps/web/tests/workspace.spec.ts uses separate browser contexts, checks independent sessions and keyboard site switching and exercises operations and supplier views. It uses the default Arch Road expiry scenario and records local screenshots under the ignored test output directory.

## M2 rehearsal

Run apps/api/tests/test_relationships.py for the transactional tests of contact binding, token replacement and exact expiry, restricted sites, dual signatures, historical selection, competing requests, unsupported conditions and preserved records. The [isolated two-browser run](M2.md) uses tools/test_relationships.mjs and the rollback server. The standard test:e2e command does not write any M2 agreements.

## M3 rehearsal

Run python -m pytest -p no:cacheprovider -q tests/test_procurement.py in apps/api using the configured test database. The hotel and Lagos fixtures drive the private API. For [the browser walkthrough](M3.md), follow the isolated API startup in [M2](M2.md) after stopping the regular API. Run node tools/test_procurement.mjs from the root with PLAYWRIGHT_CHANNEL=chrome. It checks the rollback header, uses four isolated sessions and writes local screenshots to .local/qa/m3. Stop the rollback server and restore the normal API. Never run pytest during the browser transaction.

## M4 rehearsal

Use apps/api/tests/test_bookings.py on the dedicated test database. The parallel approval test uses separate transactions and temporary uniquely named copies of the writable test tables, with the regular test database marker check. Two simultaneous calls must return one creation and one stale version. One job and two audience notices remain in the test before cleanup.

Follow the [M3 isolated rehearsal](M3.md) setup described above. Run node tools/test_procurement.mjs --delivery with PLAYWRIGHT_CHANNEL=chrome. The script continues past preview using the winning supplier, separate finance and recipient contexts. Screenshots go to .local/qa/m4. Stop the rehearsal server to roll back, then restore the normal API. See [M4](M4.md) for the manual steps.

## M5 rehearsal

From apps/api with the configured local database, run python -m pytest -q -p no:cacheprovider tests/test_finance.py. Tests cover fixtures/ledger.json and fixtures/policy.json, access boundaries, split receipts, reversals, the M4 shortfall, quality escalation, reminder dates and separate trial records.

Stop the ordinary API after pytest. Follow [the isolated server setup](M2.md), then run node tools/test_finance.mjs with PLAYWRIGHT_CHANNEL=chrome from the root. The rollback header is required. The walkthrough uses three profiles and writes screenshots to .local/qa/m5. Stop the test server to roll back, then restore the normal API. The [manual rehearsal](M5.md) also covers the final settlement.

## M6 rehearsal

In apps/api run python -m pytest -q -p no:cacheprovider tests/test_assistant.py. The 73 labelled questions in fixtures/assistant_requests.json cover dates, units, caps, credit, malicious notes and unsupported services. The startup gate checks the expected labels. The API tests separately exercise permissions, database isolation, expiry, handoff, revoked access, supplier bid confidentiality and the independent payment and delivery examples.

After pytest, stop the regular API and use [the isolated rehearsal server](M2.md). Set PLAYWRIGHT_CHANNEL=chrome and run node tools/test_assistant.mjs from the project root. The browser drops the first successful support response after submission. It checks the original command and one visible case before a staff reply. Check desktop and mobile captures under .local/qa/m6. Stop the rehearsal API to roll back before restoring the regular API. See [the role walkthrough](M6.md).

## Project 1.7 · Scope and controls

Run the kit checks and separately implement application tests for reverse invite races, online and offline revocation, exclusivity, hidden competitor data, credits and period locks. For gas test duplicate mass movements, incomparable readings and zero sales. For Abuja test repeated end use, consent expiry, withdrawal, dominance, differencing, incompatible periods, partial dual-fuel data, unsupported savings and geography isolation.

## Gas buyer and supplier acceptance cases · deferred application

| IDs | Positive evidence | Denial or failure |
| --- | --- | --- |
| GS17, GS28 | Distinct buyer, supplier and operator journeys. Each supports a local note. | No contact collection, analytics or outbound calls. Clear on change, discard and exit. |
| GS18–20 | Confirm signatory, scope, current evidence and both invitations. Deduplicate crossed invitations. | Wrong organisation, expired evidence, new site, unilateral terms or declined invitation cannot grant access. |
| GS21–22 | Explicit new audience, eligible suppliers, same basis, private quote revisions and human selection. | Block exclusivity, expired offers, stale approvals, rival reads, guessed record IDs, leaked messages, exports and assistant replies. |
| GS23–24 | Five authorised sites total 20,000 kg to target. Ikeja review is in 1.5 days. | Replayed transfer, stale measurement, missing evidence, wrong site and automatic reorder fail closed. |
| GS25–26 | Reconcile ₦900,000 cash and ₦300,000 agreed credit. Track a separate ₦350,000 dispute. | No reminders on disputed balances, duplicate credit, cross-customer access, unsupported margins or unauthorised forecasts. |
| GS27 | Try all sourcing modes. | No supplier liabilities even on settled weight. Buyer subscriptions remain separate. |

Use API, persistence and browser checks after explicit stage selection. Offline website checks prove illustration behaviour only.

## Diesel controls before M7

Run `python -m pytest -q -p no:cacheprovider` in apps/api against the isolated database. See [the evidence map](DIESEL_CONTROLS.md). Use a fresh rollback server for each Chrome rehearsal. Run `node tools/test_procurement.mjs --delivery` for separate requester and director sessions, then `node tools/test_finance.mjs` for the bilateral statement and evidence export. Do not run pytest while that server is active. Restore the regular loopback API afterward.

## Local Gas regression · SITE

Run the [website checks](../website/README.md). Verify 320×568, 360×640, 390×844, 568×320, 820×1180, 1280×800 and 1440×900 with forward and reverse scrolling. Verify keyboard dismissal, focus, touch, reduced motion, disclosure labels, interest note invalidation, consent, contract exclusions, verification, branch transfers, weight discrepancies and direct calculator access. Inspect requests and storage. The application suite remains independent.

## Enterprise v2.0

Run [M7](M7.md) and [the acceptance matrix](ACCEPTANCE.md) for the selected scope. Keep ENT1–3 and real devices distinct from browser simulation.

### Isolated browser sessions on Windows

Stop the ordinary localhost API first. From apps/api set `$env:DB_PORT='55433'` and run `.\.venv\Scripts\python.exe -m tests.browser_server` with the prepared local test database. Keep the Next build running on port 3000. In a second terminal at the root set `$env:PLAYWRIGHT_CHANNEL='chrome'` and run one browser script at a time. Restart the rollback server between suites. Check that /api/v1/health includes X-Local-Rehearsal set to rollback before writing any test records. Stop the server with Ctrl+C. Restore the normal [local API](LOCAL.md).

The [M7 evidence guide](M7.md#completing-device-acceptance) covers the separate loopback, temporary HTTPS, low-bandwidth and native-device checks. Keep the ordinary API stopped when using the isolated browser server.

## M8 rehearsal

- From the root run `python -X utf8 tools/quality_m8.py` with installed dependencies. The manual clean-run template in ci/quality.yml is inactive. No deployment step is defined.
- In apps/api with the virtual environment active, run `python -m ruff check .` and `python -m pytest -q` against the isolated local test database. Stop any rollback browser server first.
- With matching PostgreSQL tools and pgcrypto, run `python -m app.recovery` after tests. Use only the marked local test database with the configured local admin. The drill creates two unique databases, encrypts a dump in memory, restores, reconciles, replays and tests permission rollback before dropping only those temporary databases. Do not interrupt cleanup. No permanent backup is produced.
- Build and start the web workspace. Use separate fresh rollback sessions for `node tools/test_operations.mjs` and `node tools/test_procurement.mjs --m7-network --delivery --split`. Restore the ordinary simulation API before `npm run test:e2e`. See [the reviewer walkthrough](M8.md).

## Enterprise v2.1

Run `python -m pytest -q tests/test_exact_expiry.py tests/test_buyer_policy.py tests/test_assistant.py tests/test_controls.py` in apps/api. Test 14:59:59.999999, 15:00:00 and 15:00:00.000001 WAT at the 31 January 2027 boundary. Include a delayed confirmation, overlapping grants, duplicate commands, an old expiry event, interrupted work, a stale job, history after expiry and role isolation.

Run `node tools/test_pricing.mjs`, `node tools/test_service_menus.mjs` and `node tools/test_savings.mjs` with the rebuilt marketing snapshot. For the workspace, run `node tools/test_subscriptions.mjs` and `node tools/test_finance.mjs --controls` in separate rollback sessions. The first verifies the sample preview, focus return, administrator trial, retained review download and seller experience. A billing simulation records local data only. The isolated demonstration is separate from live access or provider acceptance.

### ENT1 · Local monthly close

Run `python -m pytest -q tests/test_enterprise.py tests/test_portfolio.py` from apps/api with the isolated database. On a fresh rollback session use `node tools/test_enterprise.mjs` from the root. It uses separate sessions for the director, approver and recipient. Verify workbook import, site subtotals, batch confirmation, read-only document access, revocation and viewport bounds. Keep physical Android and iPhone checks deferred until pre-launch. See the [rehearsal](ENT1.md).

Run `python -m pytest -q tests/test_acceptance.py` for the 90-day two-site controls, negative batches, denied tenants, exact expiry, retained evidence, offboarding and term performance. Use the isolated rollback API for `node tools/test_enterprise.mjs`. It also exercises the two-destination preview, confirmation, cost review and full-MFA report. See [control totals](ENT1.md).

For ENT2 use `python -m pytest -q tests/test_usage.py` in apps/api. Check the 20 L variance, unverified or undefined ratios, maintenance, paired transfers, duplicate evidence, stale writes, independent case decisions, appeals, exact expiry, scoped board rows and assistant citation. On the rollback-only browser API run `node tools/test_enterprise.mjs`. See the [operating rehearsal](ENT2.md).
