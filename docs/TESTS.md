# Acceptance and demonstration

Use synthetic users in independent browser contexts. Freeze the test clock using an injected dependency, never a public endpoint. Values in fixtures are contract examples. Build real application tests against the actual API, database and browser. A passed kit check proves only internal consistency of the pack.

## Founder walkthrough

1. Load the hotel buyer, confirm the simulation banner and choose Lekki Phase 1. Invite supplier A through the local sink, complete its consent and verification in another session and confirm a prepaid, non-exclusive relationship. Ensure there is no matching charge for A.
2. Ask for 600 L by 3 pm WAT. Review a hybrid audience containing A, B and C. As separate suppliers enter their fixture offers. Check exact address is hidden before booking. Attempt to see a rival offer and expect denial.
3. Confirm the recommendation and expiry. B at ₦766,000 beats A by ₦5,000. C is late. Change the price, verify the old review fails, then reset to the agreed offer. Submit two simultaneous approvals. Exactly one pending booking exists. As B reconfirm within five minutes.
4. Buyer reports payment. Attempt departure before confirmation and expect rejection. Supplier finance confirms the payment. The supplier assigns a driver. Operations cannot do so. Record dispatch and 570 L with evidence. The recipient reports a discrepancy. Expect an open 30 L case, no matching liability while disputed, a review owner and no automatic refund.
5. Simulate the agreed remedy. Recheck invoice, alerts, history and fee decision. Replay the original commands without duplicating financial entries. Try the flow again under a different tenant and expect no access. Sign out and inspect the offline shell for retained information.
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
| M5 | Unverified payment, disputed portion, duplicate allocation, credit note, settlement, duplicate historical invoice, reminders stopped, denied export, fee off and fee separately approved |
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
