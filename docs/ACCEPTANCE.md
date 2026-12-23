# Integration acceptance cases
Use synthetic organisations Alpha and Beta, two Alpha sites, one shared supplier and a user with two distinct workspace memberships. Run these in the real local suite. Reference tests check examples only. The [multi-site ENT1 close and 90-day rehearsal](ENT1.md) is available in simulation. Full acceptance remains gated.

| Requirements | Exercise | Expected result |
|---|---|---|
| LEBM01–02 | Supplier signs up, invites buyer, confirms existing terms. Reverse invitation direction. Repeat with an open-market match, private, hybrid and imported transaction for each supported sector. | Supplier pays zero and has no platform invoice, payable, commission or pending accrual. Free buyer can compare. Supplier only sees its own offers and records. |
| LEBM01,05 | Award 600 L, accept 570 L, dispute 30 L, apply credit, retry settlement and replay old fee job with stale approval. | No new supplier fee, posting, accrual or payment link. Supplier invoice reflects the agreed remedy and legitimate delivery charges. Old ledger preserved. |
| LEBM03–04 | Change a dual-role company to Business. Attempt fourth site, eleventh buyer seat, internal audit and simultaneous seat invites. Expire the simulation. | Server rejects excess and unentitled actions. No overage charge. Supplier activity, basic access and authorised existing cases remain. |
| LEBM03–06 | Enterprise site 16, user 51, expired session, forged plan, unscoped Plus, Beta export, stale paid report and revoked AI membership. | Deny each action. No accidental enrolment. External traders consume no seats. Simulations and implementation invoices add zero MRR. |
| LEWEB01–03 | Compare free participation messaging across menus, FAQ, metadata, AI, mobile and keyboard. Try negative, missing, 0 and 100% reductions, malformed money, reset, zero spend and very large values. | Explicit labels, no clipping, no submission or tracking. Keep unavailable actions gated. No price list or guaranteed outcome. Calculator matches tools/verify.cjs. |
| LEPW01–03 | Deny storage, start offline, reconnect to different organisation, lose response after accepted write, retry twice, update worker with draft open, decline push. | Draft allowlist and purge enforced. Zero automatic writes or duplicate effects. Safe update and simulated inbox. Test local device matrix. |
| LEEN01–03 | Buyer imports a month with no marketplace orders. Repeat file. Try self-approval and exposing private prices by invitation, competing quote or export. | Existing counterparties preserved. Identical replay has one effect. Disallow self-approval, private leaks and duplicate orders. |
| LEEN04–05 | ₦1m invoice, ₦600k confirmed twice under same ID, ₦100k disputed then credited, ₦300k settled. | After first confirmation outstanding ₦400k. During dispute collectible ₦300k. Applied credit leaves ₦300k outstanding. Final balance zero. |
| LEEN06,09 | Ask about a denied branch and compare permitted board pack to manual filters. | No cross-tenant inference. Totals agree with scoped source rows. Insufficient evidence labelled. |
| LESV01–03 | Flag 200 L × ₦1,200. Review, apply credit, sign off, replay same event as price saving and reverse ₦40k next period. | Initially zero realised. Recognise ₦240k once. With ₦250k costs net −₦10k. Reversal offsets ₦40k next period. Missing cost suppresses net. |
| LEEN07–08 | Tank opens at 1,000 L, receives 600 L, issues 300 L, closes at 1,280 L. Try zero generator hours, backward odometer and unsupported card swipe. | Variance 20 L. Undefined ratios stay unknown. Open review, make no automatic accusation. |
| LEEN10–11 | Simulate credential expiry, duplicate ERP payload and sibling company report without grant. | Pause, retain audit history and deny group visibility. No duplicate postings or live call. |

## Enterprise access v2.1

Use an injected time and local simulation data. Actual evidence is tracked in [the handoff](../STATUS.md) and [requirements](../requirements.csv).

| Requirement | Scenario | Required outcome |
|---|---|---|
| LEPA01 | Inspect public desktop and mobile plans, HTML source, metadata and payloads. | Four categories. Only Free shows its price. The comparison never exposes interview assumptions. |
| LEPA02 | Keyboard through navigation, calculator, mobile comparison and inactive services. | Working destinations or labelled Coming Soon states. No simulated lead submission presented as live. |
| LEPA03 | Exercise mutual invitations, an external supplier, open sourcing and a dual-role company at expiry. | Buying tools can expire while the seller workspace stays free. No accrual or commission. |
| LEPA04 | Open reconciliation as an admin, employee, supplier and an unauthorised outsider. | Appropriate preview, administrator request, ordinary supplier path or access denial. No restricted data in a preview. |
| LEPA05 | End a paid term, trial and agreed pilot at 15.00 WAT. Compare one instant before, exactly at, and one instant after. | Premium before the cutoff only. Free from 15.00 if there is no effective confirmed successor. |
| LEPA06 | Confirm a successor before expiry, after expiry, twice, or only submit payment proof. Send a stale expiry notification. | No interruption for contiguous valid terms. A late confirmation restores access prospectively. No activation for proof alone. Duplicate events have one effect. |
| LEPA07 | Activate simulated Business and Enterprise trials and a dated Plus pilot. | Confirm 14 and 30 days respectively, explicit pilot end, no card requirement, no conversion. |
| LEPA08 | Check reminders for long and short terms, trial startup, opt-out, delivery failure and prior renewal. | Eligible reminders only at the intended times. Expiry enforcement never depends on sending a reminder. |
| LEPA09 | Open a pending order, download retained evidence, resolve a dispute, try an unauthorised report and attempt a fresh advanced export. | Retain permitted history, controlled fulfilment and dispute access. Deny unrelated and premium requests. |
| LEPA10 | Retain a stale browser tab, worker, token or scheduled report through expiry. Start a job before and finish after the cutoff. | Recheck access on the server before work and protected writes. Reject unauthorised effects. Disallow offline bypass. |
| LEPA11 | Attempt changes as a non-admin, then inspect authorised billing history and confirmed contract dates. | No unauthorised purchase or change. No change to supplier balances or agreed fuel credit. |
| LEPA12 | Create a duplicate flag and a later signed correction before trial expiry. | Count only realised eligible credit once. Keep the historical summary available to authorised roles. |

For LEEN07–09 and AU10 compare [the operating walkthrough](ENT2.md) with the underlying site revisions. Verify that one transfer changes two stock balances without increasing usage. Test an unsupported card transaction, an attempted self-resolution and a single-site board including a missing previous period. Require zero automatic postings or external actions.
