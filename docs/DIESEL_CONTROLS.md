# Diesel controls before M7

17 December 2026 · Local simulation · [Workspace](http://127.0.0.1:3000/workspace) · [Windows setup](LOCAL.md)

This review covers the 20 requirements added to M1–M5 by [project 1.7](UPGRADE_1_7.md). The [tracker](../requirements.csv) names a reproducible check for each row. Earlier milestone results are historical. A local pass does not authorise live trading.

## Try the controls

Use the fictional account directory, request a code and open the local inbox. Sign out between roles or use separate browser profiles. Tabs in the same profile share an identity. Refresh the relevant panel after another person acts.

1. As **00000000017**, select **Harbour Hotel**. Start a diesel request. The eligible private relationship is the default. Follow the [three-supplier example](M3.md) to explicitly include marketplace bids. The requester cannot approve. As **00000000013**, select the same site and review the cost centre and asset before continuing to [delivery](M4.md).
2. For sealed sourcing, use **00000000001** at **Yaba Annex**. Send a marketplace request with a future reply deadline. The comparison and assistant withhold bids. Switch to **00000000003** at that site. After the deadline, review conflicts and supply an exception reason if fewer than two suppliers bid. The opening is recorded for that round. A revised round needs its own opening. New quotes default to the earliest delivery time for expiry. A supplier may set an earlier expiry. An expired bid cannot be approved.
3. Use the [private invitation walkthrough](M2.md). When the supplier initiates, the buyer selects the sites. The supplier must review those sites before activation. A crossing invitation retains both directions and grants no additional access. As operations reviewer **00000000008**, use **Delivery alerts** to see a disputed introduction reference. The referral withholds the customer name, amounts and bids. Import only selected, shared and buyer-confirmed history into management records. A management record cannot trigger an order, matching fee, payment report, allocation, credit or reminder.
4. Follow [M5](M5.md) to share a standalone fictional invoice for reconciliation. This is distinct from the private management archive. To reproduce the quantity example, enter ₦13,000,000 and verify the invoice. Open **Receipts & statement review**, then expand the invoice. As **00000000013**, enter outside PO evidence for 10,000 L at ₦1,300/L with zero freight and tax. As **00000000007**, enter the same invoice breakdown. The outside PO remains evidence only.
5. As **00000000016** at Harbour Hotel, record two independent drops with different evidence references. Accept 5,000 L on the first and 4,500 L on the second. Use zero rejected litres for missing fuel. The receiver has no price or payment controls. Refresh as buyer to see a 500 L difference worth ₦650,000 before charges. Use **Finance & reports** to dispute the affected amount with evidence. The variance alone does not change a balance.
6. Refresh both parties' statements. Confirm the same digest with distinct references or flag a difference. A material change invalidates the current confirmations while preserving prior decisions. Download the JSON evidence pack. SHA-256 of the exact UTF-8 `statement` string must equal `snapshot`. Decisions refer to that digest and are recorded separately.
7. After an agreed credit, supplier finance can propose reversal of the original credit note or document a refund against actual excess. Enter the exact amount and original reference. The buyer must separately accept or decline the proposal by reference. No funds move.

## What the tests cover

| Scope | Implementation and evidence |
| --- | --- |
| EN01 | Migration 0012 binds a grant to organisation, site, region, asset and centre. A change in scope or expiry removes access. See `test_scope_expiry` and M1 revocation tests. |
| PN01–04, PN09 | One active pair, independent invitation directions, proof, site review, disconnection, retained evidence and origin conflict flag. See `test_crossed_and_terms`, `test_customer_consent_and_selected_history` and `test_disconnection_preserves_exclusive_obligation`. |
| PN05–06, EN03 | Explicit audience selection, no automatic widening, versioned terms, signed restrictions, sealed opening and conflict checks. See `test_coverage_fixture`, `test_review_limits_and_explicit_mode_change` and `test_terms_amendment_and_privacy`. |
| AU01, EN02 | The approved snapshot binds request version, supplier offer, location, asset, cost centre, charges, currency and approvals. A transaction lock serialises monthly commitments for each buyer. See `test_maker_cannot_award`, `test_split_order`, `test_parallel_awards` and `test_stale_approval`. |
| PN07–08, AU02–05 | Shared history restrictions, independent counts, case ownership, quantity and price differences, partial and split allocations. See `test_scope_history_and_calendar`, `test_bilateral`, `test_two_bills_and_reversal` and `test_short_delivery_and_quality`. |
| AU06–08 | Confirmed adjustments, stale statement rejection, exact retry, shared digest, scoped export and redaction of prior bids. See `test_adjust`, `test_bilateral` and `test_award_pack`. |

## Completing the five reviews · migration 0013

- **EN01** uses separate grant IDs under one physical site. Sign in as 00000000013 and compare Harbour Hotel with Laundry tank. They share a location, with independent assets, cost centres, agreements and records. Under team access, grant either partition to a fictional staff member. Saving ends affected sessions. The other partition grants no implicit access. See `test_independent_asset_grants`, `test_scope_expiry` and `test_background_grant_scope`. All responses are no-store. No offline queue has been introduced.
- **PN04** preserves the first origin. A conflicting introduction requires human review with no pricing effect. Reviewer 00000000008 sees the reference, first source, date and invitation directions in Delivery alerts. Check the evidence independently, choose the verified outcome and enter a fictional proof such as DEMO-PROOF1. The append-only decision survives reconnection. No invoice or charge results. See `test_origin_decision` for both outcomes.
- **PN08** allows a buyer administrator to simulate a trial under Finance & reports → Reports. Choose Return to free participation and confirm End trial. The trial history remains. Check the same statement, evidence, exports and disputes. See `test_trial_expiry_and_opening`.
- **AU02** supports independent receipts on platform bookings as well as outside invoices. Try the [two-ticket example](M4.md#split-delivery-rehearsal). The original supplier ticket and recipient records remain separate. See `test_platform_drops` and `test_bilateral`.
- **AU06** requires a separate buyer decision for allocation reversals as well as credit reversals and refunds. In supplier finance, choose Propose allocation reversal on a posting. As the buyer open Receipts & statement review, refresh, expand the invoice, select the adjustment, enter a fresh evidence reference and copy the REV- proposal code. Rejecting preserves the balance. Approval releases the original amount once. See `test_two_bills_and_reversal` and `test_adjust`.

## Simulation limits

- Demo controls use a ₦2m per-order ceiling and a ₦5m shared monthly ceiling. Cases show a three-weekday escalation target in WAT without a holiday calendar or automated outreach. These defaults are for testing only. Unsupported payment schedules and formulas remain records only.
- Statements show the current WAT month and prior net opening. Files and evidence references are synthetic. There is no period close, external AI, supplier contact, payment or deployment.
