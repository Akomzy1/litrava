# ENT1 · Site close and portfolio controls

Local simulation for a buyer finance team using existing suppliers. All entries are fictional. This is a unilateral internal record. It creates no trading relationship, approval of an order, supplier posting, fee or payment.

## Two-person walkthrough

Use a fresh local test database for a repeatable run. The ordinary demo persists changes. Only assign the fictional approver in an isolated rehearsal, because changing a team member's site list replaces existing grants.

1. In the [workspace](http://127.0.0.1:3000/workspace), use 00000000013 and the local inbox. Select Harbour Hotel. Start the Enterprise trial in Plans & billing. Business does not include independent audit.
2. In Team access, assign 00000000017 as approver for Harbour Hotel. Use Finance & reports to enable this member at the same site for the current term. Open a separate private browser window for 00000000017.
3. As the director open Monthly close, November 2026 and Review month. Propose the example budget of 120,000,000 kobo. Leave the optional benchmark blank. Enter a fictional evidence reference such as DOC-01, check the acknowledgement and confirm. Ask the second user to review the same month and approve the site budget with their own reference.
4. Refresh with Review month. Download the November 2026 Excel template, select it in Load CSV, TSV or XLSX and review the mapped totals. Alternatively choose Use fictional example and Preview import. Use Import reviewed rows once. The order was for 1,000 L, the accepted receipt was 800 L, and the invoice was for 1,000 L. At ₦1,200/L the applied credit is ₦240,000. The confirmed payment of ₦960,000 clears the balance. Nothing counts as realised until independent review.
5. Prepare statement. Check the documented costs box and enter 20000000, 0 and 5000000 kobo for software, setup and operations respectively. Confirm. As the reviewer use Review month then Sign monthly close. Verify realised ₦240,000 and net −₦10,000. Download signed history. Ask Litrava “Explain close 2026-11” at the same site.
6. Prepare and approve a December budget. Use Offset an earlier benefit with 2026-11/PALM/INV-88, 4000000 kobo and REV-02. Submit and sign. Without documented costs net remains unavailable. November is unchanged.
7. Return to November after plan expiry to retrieve retained evidence. Renewed access is required to prepare new work.

## Review the portfolio

After step 5 use Enterprise controls, Site summary, November 2026 and Review sites. The director sees a partial subtotal until Laundry tank is signed. The Harbour-only reviewer sees one site and a net loss of ₦10,000. Neither the site count nor totals include inaccessible sites. A reopened site drops out of the subtotal. The two-site test signs a second example with different source references and ₦10,000 costs. The combined result is ₦480,000 realised less ₦260,000 allocated costs, or ₦220,000 net. A missing cost allocation suppresses net. Use Shared costs & deliveries for common expenses before submitting. Never re-enter those costs manually.

### Private supplier invitations

As the director, open Bulk invitations and Review invitation desk. Try 200 examples or paste one fictional code per line, such as DEMO-0001. Check recipients before choosing rows. On a fresh database 180 qualify, eight are duplicates, five invalid, four suppressed and three already connected. Review the text and acknowledge the selection. Queue the chosen invitations once and expand Last batch to inspect individual outcomes. Clearing or editing the list removes prior approval. A repeated code cannot generate another message for this organisation. The seven-day messages exist only in the simulation outbox. No real addresses, contact upload, delivery, automatic acceptance, data sharing, verification, fees or credit are involved.

### Named read-only review

1. As director, enable the existing fictional Harbour Hotel recipient 00000000016 for this site and term in Finance & reports. This seat retains its ordinary site role. A document grant never adds finance authority.
2. In Enterprise controls select Auditor access, November 2026 and Review access. Choose PALM/INV-88 and the recipient. Set a duration from 1 to 168 hours, review and authorise. The subscription end caps the duration.
3. Sign in separately as 00000000016 at Harbour Hotel. Open Audit room and Check shared documents. Read the single invoice. Ordered value is ₦1,200,000 and accepted value is ₦960,000. No close export, editing, cost allocations or other invoices appear in the room.
4. As director revoke the grant. Further reads fail immediately. An open document is rechecked every ten seconds and on return to the tab. Refresh the list to verify removal. Reopening the statement, losing permissions or reaching expiry also blocks reads. Revocation remains available to an authorised director after subscription expiry.

The room uses existing named simulation members only. Independent external identities, public links and a separate auditor onboarding flow are outside this rehearsal.

## Data boundaries

Use the exact header from the example. Paste plain values from Excel or select a UTF-8 CSV, TSV or [XLSX template](../apps/web/public/diesel-history.xlsx). The workbook reader accepts a single visible sheet with contiguous rows, no formulas, external links or macros. It reads inline or shared strings, numeric values and conventional 1900-system Excel date serials. Keep the source under 128 KiB and the mapped text within 1,350 characters. The API returns mapped text for confirmation and retains no workbook file. Use the template layout or export plain values if a spreadsheet editor adds unsupported parts. No automatic vendor matching. Up to five complete single-drop diesel lines per batch within the local request limit. Reference fields accept uppercase codes. Rates, tax and freight are kobo. Quantities are integer litres. Use ISO dates. A dash pairs with zero for absent payment or credit evidence. Missing receipts, excess allocations and offsetting mismatches require reconciliation before import.

The PO total reserves the approved period budget for historical review only. An evidenced rate comparison requires a frozen pre-period approval with equivalent product, service location, tax, freight and terms. A line with a correction cannot also earn price savings. Enter only the site's attributable share of costs. Ageing uses month end. Contested balances are excluded from collectible and overdue totals. Open balances require a follow-up owner and date. An authorised second reviewer can reopen the latest period on a reason reference, preserving earlier signed versions. Use later offsets once another month exists.

Use the existing private invitations and agreement screens for bilateral terms and Finance & reports for supplier dispute resolution. Imported lines stay private even if a vendor is later invited. No lookup of a supplier account is performed.

## Close a multi-site purchase

Use a fresh isolated demo and an ended month, for example October 2026. Keep the full simulation separate from live buyer information.

1. Follow the account setup above. Assign 00000000017 to both Harbour Hotel and Laundry tank and enable the reviewer. Sign back in after any grant change. Both sites share a location but have distinct budgets. Prepare and approve a 120,000,000 kobo budget at each site for the same month.
2. As 00000000013 open **Enterprise controls → Shared costs & deliveries**, choose the month and select **Load open sites**. Only sites you prepared with independently approved open budgets appear.
3. Choose **Try two fictional drops**. One approved 1,000 L order covers two 500 L drops. Each receipt accepts 400 L. The invoice totals ₦1,200,000. Each site shows ₦600,000 billed, ₦480,000 paid and ₦120,000 credited. This example uses 11,000,001 kobo of shared costs. With equal weights, one site receives the extra kobo.
4. Review the preview and verify each proposed split against supporting evidence. Confirm once. Reopen **Monthly close** and select **Review month** at each site. Submit separately and have the second person sign each site. No consolidated net appears until all visible sites have signed with documented costs.
5. For a separate shared-cost schedule, turn off the order option. For additional purchases turn off costs. Supply a unique reference per batch. Shared costs cover all three cost categories for the selected site month. Once recorded, the schedule stays locked through returns and reopening. Incorrect locked allocations require review outside this demonstration. Never duplicate them with another reference.

The batch supports two to five distinct destinations per order and one receipt per destination. Use a single row of the existing diesel template with MULTI in the receipt column. Keep the aggregate quantities, freight, taxes, confirmed payment and applied credit on this row. Supply the individual receipt references and quantities separately. The API checks all three litre totals. It allocates freight and tax by ordered litres, credits by documented variances and payments by undisputed amounts. Shared costs follow positive weights. Largest remainders distribute indivisible kobo in stable site order. This rule is a proposal for finance review. Stop if the supplier agreement requires a different split.

## Subscription reporting

Use the two local codes for the full operations reviewer 00000000008. Open **Subscription activity**, enter optional net recurring monthly rates in kobo and select **Review subscriptions**. Only active, confirmed paid simulations affect the scenario. Booked monthly recurring revenue stays at ₦0. Trial, pilot, pending, fuel, taxes, legacy records and one-off services add nothing. No rate is saved and no price is published.

The window counts paid terms ending during the preceding 90 days. A confirmed successor effective exactly at expiry counts as renewal, including plan changes. A later confirmation cannot erase the lapse. Churn here measures lapsed terms divided by ended terms, and is unavailable for an empty cohort. Upcoming expiries without successors and cancellation requests can overlap. There are no customer-level disclosures.

## Historical and offboarding rehearsal

Run `python -m pytest -q tests/test_acceptance.py` inside apps/api using the isolated test database. The synthetic window covers 2 September through 30 November 2026 inclusive. One supplier reference spans two sites. A second tenant and supplier attempt access. The historical rehearsal imports three orders across six independently signed site periods. No real billing, delivery or time tracking occurs.

| Month | Billed | Confirmed paid | Credit applied | Disputed at close | Recognised |
| --- | ---: | ---: | ---: | ---: | ---: |
| September | ₦1,200,000 | ₦960,000 | ₦240,000 | ₦0 | ₦240,000 |
| October | ₦1,200,000 | ₦960,000 | ₦0 | ₦240,000 | ₦0 |
| November | ₦1,200,000 | ₦1,200,000 | ₦0 | ₦0 | ₦100,000 |

The September credit is counted once. October's unresolved shortage stays outside collectible and overdue balances, with an assigned owner and follow-up date. November compares 1,000 accepted litres at ₦1,200 with a frozen ₦1,300 baseline. Total recognised value of ₦340,000 less ₦330,000.03 costs gives ₦9,999.97 net. The exercise establishes financial control totals only. Staff hours and time to agreement remain unmeasured and require a consented study before making efficiency claims.

At the exclusive end, premium analysis and writes stop. Authorised users retain signed evidence unchanged. Removing a reviewer ends their session and denies further downloads while the director keeps access. The existing retained records and open obligations survive. No external pilot or deletion is authorised.
