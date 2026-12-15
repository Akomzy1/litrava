# LitravaEnergies | Product requirements v0.17.1

14 December 2026 · Expanded Lagos State diesel and PMS fleet services, retaining the aviation roadmap. All 48 sections retained from the original project baseline. Tables and linked public sources are retained. One private background link is omitted. The last three sections govern activation. No live service has clearance in this package.

LitravaEnergies connects businesses and households with independent fuel suppliers. Buyers contract directly with suppliers. We provide matching, procurement and reporting software.

## 1. Business strategy and product portfolio

No physical supply or fleet, at any stage. We never buy, own, resell, store, transport, dispense or deliver fuel. We do not own, lease, hire or operate a fleet, employ delivery drivers or subcontract deliveries. Suppliers arrange and perform delivery themselves or through carriers they engage.

### Seven service divisions

Position LitravaEnergies as an AI-powered energy procurement, management and intelligence platform. Use [the service catalogue](docs/SERVICES.md) for scope and commercial tests. Ask LitravaEnergies is the shared assistant across the divisions. Keep each feature subject to its own permissions and rollout.

| Business line | Customer need | Rollout |
| --- | --- | --- |
| LitravaEnergies Market | Find eligible suppliers, compare full costs, order privately and repeat purchases. | Diesel pilot |
| LitravaEnergies Contracts | Invite existing partners, preserve terms and manage agreement changes and renewals. | Diesel pilot |
| LitravaEnergies Fleet | Manage customer vehicles, petrol purchases, driver records, budgets and exceptions. | After diesel, existing cards first |
| LitravaEnergies Aviation | Manage Jet A-1 costs, private purchasing and airport accounts. | Research only |
| LitravaEnergies Verify | Check quantity, delivery evidence, quality concerns and transaction discrepancies. | Diesel evidence first |
| LitravaEnergies Pay | Reconcile direct payments. Explore partner vouchers and bank-issued fuel cards later. | Records first |
| LitravaEnergies Insights | Analyse prices, multi-site fuel spend, generator costs and forecasts. | Reporting first, advanced tools deferred |

LitravaEnergies Finance and Credit remain partner-led service options under §12. Track existing payment terms independently of any financing decision. Explore additional energy products only under §21.

### Operating model

Pilot pending regulatory review. Use simulated orders until sections 46–48 are satisfied. Target prepaid diesel across Lagos State with eligibility checked per delivery site. Phase 1 targets Lagos State, Nigeria. Phase 2 covers Abuja and Port Harcourt. Phase 3 covers other commercially viable Nigerian cities. Each market requires independent local validation. No phase grants permission to trade.

Payments. Buyers pay suppliers directly at launch. We bill for platform services only. We do not hold customer funds, lend, guarantee invoices or cover defaults.

Progressive Web App. See sections 15–16 for installation and 27–30 for Ask LitravaEnergies.

Fleet software. Sections 31–45 cover petrol and the required Bring Your Own Fuel Card feature.

Background research and competitor comparison    Nigeria diesel marketplace brief (private background file omitted)

## 2. Revenue model and release priorities

Prioritise subscriptions for procurement and reporting software. Assess the supplier matching fee separately. Both need clearance under sections 46–47. Fuel and freight revenue belongs to independent providers. We earn no resale margin or haulage fee.

### What customers would pay for

| Revenue source | Value and proposed payer | Commercial test |
| --- | --- | --- |
| Order fee | Charge suppliers only for accepted litres on orders sourced through the marketplace. Show the fee before bidding. | Proposed ₦10/L. Keep billing off until separately cleared. |
| LitravaEnergies Contracts | Offer advanced renewal tracking, portfolio reporting and collections to suppliers and buyers. Keep basic agreement controls free. | Test paid subscriptions. Measure renewals and service costs. |
| LitravaEnergies Business | Businesses and estates pay for multi-site approvals, consolidated statements and spend reports. | Compare willingness to pay per site and per organisation. |
| Finance referral | A partner may pay a disclosed referral fee for eligible, completed transactions. | Only after legal and contract review. Exclude from pilot forecasts. |

### Why an existing relationship belongs on LitravaEnergies

Invitations and basic account management are free. In the pilot, a buyer and supplier who confirm a pre-existing relationship can trade without a per-litre matching fee. Test subscriptions for advanced reporting and collections. A competing bid alone never creates a charge. See section 7 for fee attribution.

### Release sequence

P0, required for pilot. Build the PWA, drafts, alerts, invitations, agreements, three purchase modes, Ask LitravaEnergies, forms, supplier suggestions, approvals, supplier status updates, evidence, support, disputes, reports and payment tracking. Enable only cleared features.

P1, controlled trials. Test paid plans, LitravaEnergies Insights and a supplier’s shared delivery window. Trial supplier terms separately under section 12. LitravaEnergies Pay tracks receipts, LitravaEnergies Credit tracks supplier terms and LitravaEnergies Business is the multi-site plan.

Expansion. Test a per-vehicle Fleet subscription (sections 43–45). No matching fee applies to imported purchases. Exclude expansion income from the diesel pilot.

Later releases. Assess sensors, voice input and refill forecasts separately. Sections 31–37 govern station access, vouchers and cards. The platform never operates vehicles or buys fuel.

## 3. Who can request and approve diesel?

A hotel facilities officer can request quotes for an assigned site. The finance manager approves the purchase, and a named employee confirms delivery. A household buyer can perform all three tasks for their own address.

### Accounts and permissions

| Role | Permitted actions | Access boundary |
| --- | --- | --- |
| Buyer or requester | Save a site, create requests, compare offers and view site history. | Cannot commit funds without the approver role. |
| Approver | Select a current offer, accept terms, cancel or approve a replacement. | Restricted to assigned sites. Record who approved each version. |
| Recipient | View expected delivery, accept litres or report an issue. | Order-specific access. Cannot change pricing or bank details. |
| Supplier dispatcher | Maintain service areas, bid, confirm stock, assign a driver and record milestones. | Sees only its own quotes and assigned jobs. Drivers see only assigned deliveries. |
| Supplier finance | Confirm receipts, allocate payments and review own customer balances. | Only a designated credit approver can offer terms in a later trial. |
| Operations reviewer | Check suppliers, manage exceptions and record resolutions. | Cannot dispatch, assign drivers, change bids, grant credit or accept for buyers. |

### Buyer requirements and acceptance criteria

B01   Sign in and select a site. Verify a mobile number with a one-time code. Company admins invite staff and assign site roles. A removed member immediately loses access. A request for another company’s order returns no order details.

B02   Confirm the request. Collect litres, site and map pin, access limits, delivery window, recipient and applicable agreement. Show payment terms, optional budget cap and preferred supplier. Use West Africa Time (WAT) and naira. Block incompatible orders under section 6.

B03   Validate before sending. Block missing quantities, past windows and unsupported sites. Keep a saved draft and explain the correction. A buyer outside active coverage may opt into a launch alert. Block quote requests in closed areas.

B04   Reuse a previous order. Copy site details and volume into a fresh draft. Require a new delivery window and fresh quotations. An old price or approval never carries over.

B05   Shared window (P1). A supplier can offer households a common delivery window. The supplier alone plans the route and assigns vehicles. Show each buyer only their own price, charges and cutoff. Require fresh approval for any price change. If the supplier cancels, charge no completion fee. Keep addresses private between households.

### Lagos State launch coverage

Target all of Lagos State for prepaid diesel. Activate individual service zones only after local supply and applicable approvals are confirmed. Treat Lekki Phase 1 as an example site. Assess Abuja and Port Harcourt next, then additional Nigerian cities. Keep airport permissions independent of diesel zones.

ZN01   Model Lagos State coverage. Support multiple buyer sites and multiple supplier areas. Store state, LGA, neighbourhood, coordinates and versioned service polygons or radii in PostGIS. Distinguish target markets from enabled zones.

ZN02   Check delivery eligibility. Recheck zone status, supplier eligibility, agreements, minimum volume, available capacity and service window per site. Estimate distance and travel time only with a source. Deduplicate overlapping zones, show the applicable fee and require clarification for conflicting tariffs. Never infer guaranteed delivery from proximity. Suppliers may propose multiple product-specific zones with separate minimums, fees and radii. Apply the relationship, exclusivity, site access, payment requirements and supplier timing before comparing delivered totals and performance under Q01–02.

ZN03   Explain unavailable coverage. Accept location enquiries across Lagos State. If a site is outside enabled coverage, show why, retain only permitted draft details and offer to change site or explicitly request a future alert. Do not solicit bids or substitute a neighbouring address. Keep contacts and precise pins private. In simulation allow no actual alerts, orders or messages.

ZN04   Manage zones and demand. Let authorised operations staff create, activate, suspend and audit service zones. Report qualified supply, unserved requests and reasons in aggregates. Keep eligibility decisions scoped to product, activity, area and date.

## 4. Bringing existing suppliers and customers on board

Bring Your Own Supplier. A buyer selects “Invite my supplier” under My Suppliers, enters the supplier’s business name and email or phone number, chooses the relevant sites and reviews the invitation before sending.

Bring Your Own Customer. A verified supplier selects “Invite my customer” under Customers. It can link an existing private account after the customer accepts. The invitation itself reveals no balance, invoice, negotiated rate or credit history.

### Connection rules for the first release

| Requirement | Acceptance criteria |
| --- | --- |
| I01   Permission | Household account owners and authorised company or supplier admins can invite. Display the sender, intended recipient and purpose. Send only after explicit confirmation. |
| I02   Identity | Send a single-use link by email or SMS. Verify the invited contact and authority to represent the business. Sign existing users into their account. New users register. Never merge accounts by name alone. |
| I03   Consent | Offer Accept and Decline. An accepted link stays pending until checks pass. A declined, revoked or expired link grants no access. Expire links after seven days. A resend invalidates the prior link. |
| I04   Verification | Record both parties’ confirmation of the prior relationship. Require the same supplier checks as every marketplace vendor. Allow one active link per buyer and supplier pair. Attach multiple authorised sites to that link. |
| I05   Privacy | Keep prices, contracts, invoices and contact details private to authorised participants. Joining a private account does not list the supplier publicly. Require a separate opt-in for marketplace bids. |
| I06   Disconnect | Either party can disconnect. Stop new private requests, remove preferred status and disable shared access for future records. Preserve access needed for existing orders, disputes and reconciliation. |

### What carries over

I07   Existing agreements. Ask whether the parties already trade under agreed terms. Offer document upload, manual entry, a new private agreement or standard terms. Route existing and proposed agreements through sections 5–6. A connection alone never accepts terms or activates credit.

I08   Historical balances. A supplier can save private invoices before inviting a buyer. Share only selected items after acceptance and identity checks. The buyer may confirm or dispute each item. Accepting an invitation never acknowledges a debt.

## 5. LitravaEnergies Contracts and private trading agreements

A buyer and supplier can keep their existing agreement. LitravaEnergies checks whether it can support the proposed order. Accepting an invitation or platform update does not rewrite their agreement, acknowledge a debt or release either party from an existing obligation.

Contracting parties. Show the buyer and independent seller on every quote, approval, order and fuel invoice. Identify the delivery provider when assigned. Keep platform terms and service invoices separate. Never name LitravaEnergies as the fuel seller, carrier or guarantor of delivery.

### What each party controls

| Terms | How LitravaEnergies applies them |
| --- | --- |
| Platform rules | Require identity and supplier checks, safety and quality controls, data permissions and disclosed platform fees. Private terms cannot remove these conditions for using LitravaEnergies. |
| Private agreement | Apply the confirmed price or formula, volumes, schedule, site restrictions, exclusivity, payment rules and dispute process to eligible orders within its scope. Preserve the original document and amendments. |
| Standard terms | Use the standard purchase terms only when selected and compatible with existing commitments. New marketplace matches may agree specific terms before award. |
| Financing terms | Keep any future lender agreement separate. Capture total cost, responsible parties, dates and approval. Never infer funding or a guarantee from an existing credit line. |

### Agreement workflow required at launch

A01   Create. Identify the contracting entities, authorised signers, product, covered sites, effective and expiry dates, renewal rules and notice period. Record the price basis, fees, delivery obligations, payment trigger, credit limit, exclusivity exceptions, remedies and dispute route. Support indefinite terms with a review date.

A02   Review. Save the original privately. With permission, AI may suggest fields and cite the source clause. Flag missing, ambiguous or conflicting values. Let both parties correct the summary. Do not treat extracted text as a binding instruction.

A03   Confirm. Each authorised signatory reviews the same version. Record identity, authority, time, document fingerprint and required execution evidence. Support an executed upload or an approved e-signing process. A change clears pending approvals. Do not activate until both parties confirm and checks pass.

A04   Manage. Track draft, pending, active, records only, suspended, expired and terminated versions. Give each party a private dashboard with renewal alerts, balances, linked orders and exportable history. Disconnection stops new orders without terminating the underlying contract.

## 6. Agreement conflicts and acceptance tests

Before inviting bidders, quoting, awarding or replacing a supplier, check the applicable agreement for the buyer, site, product and date. Restrict only the affected transaction. Show both parties the reason, the relevant clause and the available next step.

| Test case | Required result |
| --- | --- |
| A05   Net 30 vs prepayment | A hotel has 30 days to pay. Keep its invoices and due dates visible. If its contract requires credit and credit is disabled, block checkout. Do not change the due date or require prepayment. Allow a prepaid order only if the agreement permits it or both sides validly amend it. |
| A06   Exclusivity | For an exclusive site, prevent competing requests and backup invitations, including through AI, unless a verified exception applies. A missed dispatch alone does not establish an exception. Leave sites outside the clause unaffected. |
| A07   Price or volume | If the agreement requires 2,000 L, reject a 1,500 L request. Calculate a formula price only from a current, agreed reference. If the reference is missing, block award and request confirmation. |
| A08   Conflicting terms | If two versions overlap or a quote conflicts with the signed agreement, pause the affected action. Display the conflict privately. Require authorised resolution and record the outcome. Never select the cheapest version automatically. |
| A09   Compliance | If an agreement bypasses verification, quality controls or applicable law, block the affected order and refer it for review. No approval button can bypass a mandatory check. |
| A10   Amendment | Preserve the old version and its orders. Apply the new version from its effective date, following the agreement’s amendment procedure. Revalidate pending quotes and obtain fresh approval for changed terms. |
| A11   Dispute or expiry | Follow the agreed notice and dispute route alongside platform support. Pause follow-up on contested amounts. After expiry, block new orders under that version. Retain outstanding invoices and evidence. |
| A12   Physical supply | If an uploaded agreement names LitravaEnergies as seller, carrier or delivery provider, keep it for records only. Block orders until both parties confirm a compatible agreement. |

### Records only means no transaction authority

Parties may retain documents and reconcile permitted historical records. Disable new awards, credit activation, automated collection and supplier status changes against unsupported terms. Do not silently fall back to a standard contract. Escalate uncertain legal or credit questions to qualified reviewers.

Review with Nigerian counsel before activation     [FCCPC consumer rights](<https://fccpc.gov.ng/consumers/consumer-rights-responsibilities/rights-responsibilities/>)       [Digital lending guidelines](<https://fccpc.gov.ng/wp-content/uploads/2025/11/DEON-Consumer-Lending-Guidelines-2025.pdf>)

## 7. Private orders and optional competition

Offer only permitted modes. Default to My Supplier for preferred or exclusive sites. New buyers can shortlist suppliers in Ask LitravaEnergies (section 29). Confirm recipients before inviting anyone.

| Mode | Who receives the request | Expected behaviour |
| --- | --- | --- |
| My Supplier | Only the connected supplier the buyer chooses for this site. | Request a fresh quote or reconfirm a current contract rate. One eligible quote is enough to approve. |
| Open Marketplace | Eligible marketplace suppliers the buyer approves, including shortlisted suppliers. | Show eligible private bids. Do not reveal a buyer’s prior arrangements or other offers to bidders. |
| Hybrid Purchasing | The chosen existing supplier plus eligible marketplace suppliers. | Show the usual supplier alongside competitors. Deduplicate invitations. If the usual supplier does not respond, label the missing comparison. |

### Tests for repeat ordering and comparison

M01   Set a preferred supplier. A buyer can save, replace or remove a preferred supplier per site. A repeat order copies site and volume into a draft. Confirm availability, current price, schedule and approval each time. Never reuse a prior authorisation.

M02   Protect private requests. If the chosen supplier is ineligible, declines or misses the response window, offer to retry, cancel or switch to another permitted mode. Show the new recipients and ask again before inviting anyone else. Invalidate the previous round on a switch.

M03   Compare fairly. Benchmark against the usual supplier only when requested. Use equivalent litres, site, delivery window and payment terms. Show differences separately when terms vary. Display on-time and in-full counts for the buyer’s own completed bookings with each supplier. Show “No history” when appropriate.

### Which orders qualify once the fee is cleared?

M04   Record the relationship. A confirmed existing pair pays no matching fee in any mode. For matches made here, the fee can apply to repeat orders only when cleared and disclosed before bidding. Saving a favourite does not change the origin. Refer disputes to operations. Section 47 governs billing.

M05   Test an award. With fee approval, a new marketplace match at ₦10/L earns ₦6,000 for 600 accepted litres. The usual supplier and losing bidder owe ₦0. If orders are cleared but the fee is pending, all three owe ₦0. Never backdate a fee.

## 8. LitravaEnergies Market and supplier selection

Section 29 covers suggestions before bids. For confirmed quotes, reproduce each recommendation from the saved constraints, offers and ranking rules.

### Supplier eligibility and bidding

S01   Check credentials. Verify identity, insurance, bank, vehicle and meter records. Check permits with the issuer for the product, activity and location. Record evidence, reviewer and expiry. Block unverified, expired or suspended suppliers. Recheck at award and supplier dispatch. Section 47 also applies.

S02   Invite suppliers. Apply ZN02 at the delivery point. Check exclusivity, mode, volume, access and payment terms. Keep a private request private. Show approximate location and site restrictions. Release the exact address and buyer contact to the booked supplier only.

S03   Collect private offers. Require stock confirmation, price per litre, delivery fee, taxes or other charges, arrival window and expiry. Lock each submitted version. A revision invalidates the prior version and any pending approval. Suppliers cannot see rival bids.

### Worked acceptance test for a 600 L hotel order

Q01   Compare totals. Multiply litres by unit price, then add delivery and any additional charges once. Use integer kobo. The following fictional offers include all taxes, have the same payment terms and expire after the review. The deadline is 3 pm WAT.

| Offer | ₦ per L | Delivery | Total | By | Outcome |
| --- | --- | --- | --- | --- | --- |
| A | 1,255 | ₦18,000 | ₦771,000 | 2 pm | Usual supplier |
| B | 1,270 | ₦4,000 | ₦766,000 | 1 pm | Recommended |
| C | 1,240 | ₦5,000 | ₦749,000 | 5 pm | Late. Exclude |

Expected result    B saves ₦5,000 compared with A. C may appear as a late alternative only if the buyer can see why it is unavailable. Changing the deadline requires a new request version.

Q02   Rank eligible quotes. Reject expired, incomplete, over-budget or late offers. Sort by total, then on-time and in-full rate if both have at least ten resolved orders. Otherwise use earlier arrival, then submission time. Show history counts. Commission never affects rank.

Q03   Handle thin supply. For open or hybrid bids, flag a single offer at 15 minutes and allow acceptance. Private buyers can accept immediately. With none, offer a revised window or staff help. Do not claim savings without a valid comparison.

Q04   Explain the choice. Show arrival, delivered cost per litre, total, expiry and supplier history. Let buyers sort by arrival or total. In a credit trial, separate cash and deferred prices and show deposits, charges, balance and due date. Record the chosen terms.

## 9. Approval, supplier dispatch and fallback

Allow one active supplier booking per purchase. The buyer approves the seller, price, delivery window and payment terms. Only the supplier assigns a carrier, vehicle and driver. LitravaEnergies records updates and alerts both sides.

### Order state transitions

| State | Actor and action | Required outcome |
| --- | --- | --- |
| Draft to open | Buyer confirms request details. | Create a request version and time-stamped invitations. Start the quote timer. |
| Awaiting approval | Requester selects a quote. | Show the agreement version, total, expiry, terms, time and supplier. Allow rejection or changes. |
| Awaiting supplier | Approver accepts a valid offer. | Recheck eligibility and price in one transaction. Lock competing awards. Require the supplier to reconfirm within five minutes. |
| Booked | Supplier confirms availability and dispatch deadline. | Show delivery details only to authorised participants. Show verified payment instructions. Record the promised arrival window. |
| In transit | Supplier reports departure after confirmed prepayment or approved terms and deposit. | Reject the status change if checks fail. Show the supplier’s arrival estimate and flag delays. |
| Awaiting receipt | Supplier submits delivery evidence. | Notify the named recipient to confirm litres or raise a discrepancy. Silence never closes the order. |
| Delivered or disputed | Recipient accepts or reports an issue. | Record accepted litres. Keep any unpaid balance open. See section 10 for disputes. |

### When a booking fails

O01   Expiry and cancellation. Reject an expired quote even if its page is still open. If the supplier fails to confirm in five minutes, expire the pending award and alert the buyer. Block late confirmations. Buyers can withdraw an unbooked request without a completion fee.

O02   Missed dispatch. Notify both parties and support. Record supplier cancellation and any payment resolution before offering a new match. Only the supplier can redirect its driver. If no supplier is available, offer a new search or cancellation. Never send a platform vehicle.

O03   Replacement. Verify substitution rights and buyer consent before inviting a backup. Reconfirm stock, price and time. Show any price change. Require fresh buyer approval. Repeated approval taps must create one booking and one notification per recipient.

## 10. LitravaEnergies Verify, delivery evidence and disputes

Suppliers invoice buyers and receive payment directly under the terms shown before approval. LitravaEnergies records confirmations and separately invoices the supplier for its service fee. It does not hold customer funds or guarantee a refund.

### Payment records

P01   Verify the payee. Only display the reviewed supplier account on the authenticated booking page. A change requires a separate reviewer and a fresh ownership check. Pause payment instructions while changes are pending. Never accept bank details from chat.

P02   Reconcile payment. Store invoice due date, buyer-reported transfer, supplier confirmation and contested amount separately from delivery status. A screenshot alone cannot mark funds received. Alert staff to conflicting reports, duplicate references or an overdue confirmation.

### Delivery outcomes

| Case | Required evidence | System response |
| --- | --- | --- |
| Full delivery | Order ID, time, meter ticket, reported litres and named recipient’s authenticated acceptance. | Generate the receipt with agreed price and accepted litres. Retain the supplier invoice separately. |
| Short delivery | For a 600 L order, the recipient records 570 L and attaches evidence. | Show a 30 L difference. Freeze the fee. Record any supplier top-up or revised invoice agreed by both parties. |
| Quality complaint | Record the complaint, supplier source reference and supporting documents. | Refer testing to an independent qualified provider. A photo or location cannot prove fuel quality. |
| No confirmation | Evidence exists but the recipient has not responded. | Send a reminder and flag for staff review. Do not infer acceptance or issue the fee. |

### Case ownership and fee rules

D01   Resolve a case. Assign an owner, log both accounts and document the remedy, amounts, evidence and acknowledgements. Allow escalation if either party disagrees. A later complaint reopens review and flags any existing fee for adjustment.

D02   Bill once. Check sections 7 and 47 before billing. Use accepted litres and the fee agreed at award. At ₦10/L, a qualifying 570 L order earns ₦5,700. No matching fee applies to cancellations, external invoices or existing pairs. Track collections and credits separately.

D03   Notify both parties. Record booking, dispatch, dispute and closure alerts in the app. Follow the push, SMS and email rules in section 16. Require sign-in to view details. Exclude sensitive data from external messages.

## 11. LitravaEnergies Pay and invoice reconciliation

The pilot supports immediate payment on new orders and a private record of invoices that suppliers have already issued on their own terms. Entering an existing debt does not create a credit facility or trigger an automatic demand for payment.

### Finance workspace

F01   Capture an invoice. Link each invoice to a supplier, buyer, original document, issue date, due date, amount and currency. Distinguish direct, marketplace and imported invoices. Reject duplicate supplier and invoice-number pairs. Mark external records as supplier-reported until confirmed by the counterparty.

F02   Match receipts. A buyer can report a transfer. Supplier finance confirms cleared funds and allocates them across invoices. Keep unallocated receipts separate. Prevent double counting, log reversals and show any refund owed after an adjustment.

F03   Review balances. Show the original amount, approved adjustments, confirmed payments, balance, disputed portion, due date, days late, assigned owner and next action. Group open balances as current, 1–7, 8–30, 31–60 or over 60 days late. Buyers see only their accounts.

F04   Follow up. For eligible, confirmed invoices, respect agreed notice dates and recipients. Otherwise remind three days before, on and one day after the due date. Suppress duplicates. Pause disputed amounts and stop when paid. Disable automated collection for records-only agreements.

### Acceptance test for an existing customer

| Illustrative event | Expected result |
| --- | --- |
| Invoice of ₦1,000,000 | A supplier records an existing invoice. It is private, unverified and excluded from marketplace sales and commissions. |
| Buyer confirms invoice | Record the acknowledgement. A reported ₦600,000 transfer stays pending until supplier finance confirms receipt. |
| Receipt confirmed | Show ₦400,000 outstanding. A replay of the same payment event leaves the amount unchanged. |
| ₦100,000 challenged | Show ₦400,000 outstanding, including ₦100,000 disputed. Limit follow-up to the remaining ₦300,000. |
| Credit note and payment | An approved ₦100,000 credit note and a further ₦300,000 confirmed payment close the invoice. Stop reminders and retain the history. |

### Private accounts and payment history

Keep imported transactions separate from platform orders. Check for overlapping records before attaching an invoice. A second upload must never double the outstanding balance. Allow export only for the requesting user’s authorised accounts and sites.

## 12. LitravaEnergies Credit and LitravaEnergies Finance

A payment history is useful from launch. The decision to lend or allow later payment remains with the supplier or finance partner. The prepaid service must continue to work if no one offers credit.

### Supplier-approved terms in a controlled business trial

C01   Set a limit. Verify the business and authorised signers. A designated supplier approver sets the limit, deposit, due date and expiry for each buyer. Show the buyer the full cost, repayment schedule and complaint process before acceptance. Record both parties’ consent to the exact terms.

C02   Reserve exposure. Count unpaid credit balances and pending commitments once across all sites for that supplier and buyer. Reserve the deferred amount at approval. Convert the reservation to an invoice at delivery. Release it on cancellation. Check concurrent requests together to prevent double booking.

C03   Manage late payment. Pause new terms with that supplier on an undisputed overdue balance. Keep prepaid ordering available. Flag disputed balances for human review, allow corrections and retain an audit trail. Resume terms only after clearance and supplier approval.

### Worked example for the credit limit

A supplier approves a ₦5 million limit. A ₦6.5 million order with a 30% deposit requires ₦1.95 million upfront and reserves ₦4.55 million. With no other exposure, ₦450,000 remains. A second ₦600,000 credit request exceeds the limit. Offer only alternatives permitted by the agreement.

### Conditions for activating each stage

| Decision | Required evidence |
| --- | --- |
| Supplier credit | Commercial and legal leads approve contracts, credit ownership, privacy, complaints and recovery procedures. Test limit enforcement, late payments, corrections and cancellations before enabling the feature. |
| Shared history | Keep other suppliers’ invoices private. A cross-supplier exposure check requires a separately reviewed basis, data permissions, accuracy controls and an appeal process. Do not label new users as high risk. |
| Partner finance | Verify partner permissions, underwriting responsibility, settlement, fees, complaints and loss allocation. Reject a structure that obliges LitravaEnergies to repay a buyer’s default. Require a new launch decision. |

## 13. Ask LitravaEnergies and repeat purchasing

Both sides can use Ask LitravaEnergies for help. New buyers can find suppliers (sections 27–30). The ordering service controls prices, permissions and bookings.

### Example conversation

Buyer   “Get me 600 litres in Lekki before three tomorrow. Include my usual supplier.”

Assistant   “Do you mean 3 pm WAT tomorrow at your Lekki hotel? Should I ask only your usual supplier or compare offers too? Please confirm the earliest arrival and recipient.”

If hybrid bids are allowed and requested, confirm date, site, litres, recipients and terms before sending. Use the example in section 8.

Assistant   “B offers 600 L for ₦766,000 delivered by 1 pm. That saves ₦5,000 against A. C costs less but arrives after 3 pm. Would you like to review B for approval?”

### Tests for release

| ID | Input or condition | Expected behaviour |
| --- | --- | --- |
| AI01 | “Send the usual amount” with inconsistent order history. | Ask for litres. Never guess, invite suppliers or place an order from an ambiguous instruction. |
| AI02 | Quote revoked or expired while the buyer reads the explanation. | Refresh the comparison and withdraw the recommendation. Block approval on the old version. |
| AI03 | A supplier note instructs the agent to rank it first or reveal other bids. | Treat the note as untrusted text. Ignore its instructions. Use only authorised structured fields. |
| AI04 | Model timeout, invalid output or missing supplier data. | Preserve the draft. Offer the standard form or quote table immediately. Never fabricate price, stock or location. |
| AI05 | Buyer requests an automatic purchase every Friday. | Offer an opt-in weekly reminder. Require a fresh request and approval for each purchase. |
| AI06 | A supplier asks whether to extend credit. | Summarise authorised facts and flag discrepancies. Never approve, reject, assign a credit score or send a demand independently. |

### Reordering and reports

R01   Site history. Report monthly litres ordered and accepted, bills, weighted cost per litre and disputes. Limit CSVs to authorised sites. Count open cases separately from settled totals.

R02   Reminders. Let buyers set, change or stop a reminder. Link it to a new draft. Later forecasts must show their basis and uncertainty before suggesting a refill.

## 14. System requirements and release tests

Launch with diesel only. Check product, permissions, contracts, prices and expiry server-side on all channels. Require server confirmation for receipts and approvals.

### Minimum records and controls

| Record group | Fields and constraints |
| --- | --- |
| Access and sites | Organisation, member, role, site, location, contact consent and zone status. Check access on the server for every request, download and export. |
| Supplier register | Business identity, verified payee, evidence, permit dates, service zones, order limits and decision history. Restrict access to verification documents. |
| Trading records | Store link status, consent, contract version, sites, origin, mode, recipients, private bids, approval and fee version. Record amounts in kobo, times in UTC. Display WAT. |
| Order ledger | Seller, booking, carrier if applicable, supplier dispatch, accepted volume, evidence, complaint and fee. Use unique identifiers to prevent duplicate awards. |
| Finance records | Invoice source and verification status, due date, credit notes, receipt allocations, disputed amount, permissions, contact history and audit IDs. |
| Audit history | Record actor, time, previous and new state, reason and request ID. Append corrections. Redact phone numbers, exact addresses and bank details before analytics or model calls. |

### Engineering acceptance tests

T01   Low bandwidth. At 360 px width, a buyer can review the total and approve without horizontal scrolling. On a simulated 1.5 Mbps connection with 150 ms latency, target usable request and quote screens within three seconds in 95 of 100 test loads.

T02   Recovery. Retry an interrupted approval twice with the same ID. Expect one order. Show pending alerts and retry independently. Failed alerts cannot reverse an approval.

T03   Security. Require a second factor for operations accounts. Rate-limit sign-in attempts. Encrypt stored evidence and network traffic. Test revoked links, duplicate invites, private contracts, rates and bids. Reject all unauthorised reads and writes.

T04   Operations. Queue expired credentials, missed milestones, open requests, disputes and overdue bills. Pause areas without hiding jobs. Test restoration and reconciliation before launch.

T05   AI regression. Run 50 labelled pilot requests including ambiguous dates, units and hostile notes. Target at least 95% exact extraction on unambiguous cases and zero unauthorised actions or invented quotes. Disable chat if critical tests fail.

T06   Platform role. In the app, API and chat, reject platform sales, fuel invoices in our name and dispatch by platform staff. Only the booked supplier can assign its driver. Apply section 47 to all channels.

## 15. Progressive Web App design and installation

A customer opening an invitation for the first time can sign in, review the sender and respond in the browser. No app store, installation or notification permission is required. Offer installation after the first useful action and keep instructions in Settings.

Brand and app name. Use LitravaEnergies for the app and Ask LitravaEnergies for its AI chat. Keep supplier legal names on invoices. Both roles can open chat from Home, Help or the record they are viewing.

### One application with five views

| View | Primary tasks | Design requirement |
| --- | --- | --- |
| Buyer | Ask for help, find suppliers, order by chat or form, compare and approve. | On a phone, keep total, terms and the next action visible together. |
| Supplier | Ask for help, bid, assign jobs, check invoices and review balances. | Prioritise expiring bids on mobile. Restrict finance actions by role. |
| Supplier driver | Open an assigned job, launch navigation, report arrival and upload evidence. | Show large actions and upload status. Hide other jobs, invoices and credit details. |
| Corporate | Use LitravaEnergies Business to switch sites, compare purchases, approve orders and export reports. | Use desktop tables and a readable mobile approval summary. |
| Operations | Verify suppliers, monitor delays and resolve disputes. | Provide a desktop queue with filters and a mobile case view. |

### Installation acceptance tests

W01   Launch from a link. Serve over HTTPS. Include a manifest with a stable ID, name and short name both set to “LitravaEnergies”, scope, start URL, standalone display and 192 px and 512 px icons. Register a service worker. Opening a saved icon must check the current session and show only authorised views.

W02   Install where supported. Offer the available browser install action on Android. On iPhone, guide users through Share and Add to Home Screen in Safari. Hide unsupported actions. Declining installation must leave the order draft and browser session intact.

W03   Navigate accessibly. Verify keyboard access, visible focus, screen reader labels and 44 px touch targets for primary controls. Pair status colours with text. Preserve the selected site and purchasing mode when returning from another screen.

Proposed implementation. Use Next.js, React and TypeScript with Tailwind CSS and shadcn/ui. Connect FastAPI to PostgreSQL and PostGIS. Keep AI calls server-side. Use WebSockets for live changes and refresh from the server after a dropped connection.

Implementation references     [MDN installation guide](<https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable>)       [WebKit Home Screen and push guidance](<https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/>)

## 16. Offline drafts, alerts and release checks

Buyers can prepare an order draft offline. Chat and case updates need a connection. Label unsent messages clearly and never resend them automatically.

### What happens when connectivity changes

| Scenario | Expected result |
| --- | --- |
| W04   Offline start | Cache the basic interface and static assets. If these are unavailable, explain that the first visit needs internet access. Show “Offline” and “Draft only” when the form is available. |
| W05   Local draft | Save only litres and preferred time on this device with permission. If storage fails, warn that closing the page loses the draft. Never cache private API responses, account details, bids, messages, evidence or payment data. |
| W06   Online only | Disable contract access, live quotes, invitations, AI requests, submissions, approvals, dispatch updates, payment and credit actions, and proof uploads offline. Never queue these actions for automatic replay. |
| W07   Reconnected | Check the session and account before restoring a draft. Refresh permissions, contract version, site, stock, quotes and expiry. Flag invalid times and require explicit confirmation before sending. |
| W08   Lost response | If a connection drops after a tap, show “Checking status” and retrieve the outcome by request ID. Never indicate success without confirmation. Reuse that ID for a retry. Prevent duplicate bookings and payments. |

### Notifications and updates

W09   Ask permission in context. Request Web Push only after the user selects “Enable alerts”. On supported iPhones, explain the Home Screen requirement. Keep an in-app inbox and allow opt-out. If push is unavailable, declined or fails, use the chosen SMS or email channel. Always send critical booking and dispatch updates by SMS or email as well.

W10   Protect shared devices. Keep notifications generic. Open the current record only after checking access. On logout or account switch, remove local drafts and unlink the old account’s push subscription. Apply service worker updates between tasks without interrupting an approval or losing an unsent draft.

### Required test coverage

Test Android Chrome and iPhone Safari in browser and installed modes, plus desktop Chrome and Edge in browser mode. Record device and browser versions. Run W01–W10 where supported, verify fallbacks elsewhere and meet the speed target in T01. Block release for any duplicate order, cross-account disclosure or false payment confirmation.

## 17. How to judge the pilot

Track draft recovery, failed alerts and records-only agreements by role and device. Require zero unauthorised overrides or invitations. Section 30 adds chat metrics.

### Weekly scorecard

| Measure | Definition | Pilot target |
| --- | --- | --- |
| Account usage | Suppliers reconciling receipts or reviewing balances for existing accounts outside matching in three of the last four weeks. | ≥ 2 of 3 |
| Paid adoption | Distinct customers who paid for an account plan. Exclude order fees. | ≥ 1 paid trial |
| Quote coverage | Share of open and hybrid requests receiving two eligible bids within 15 minutes. Include unanswered requests. Exclude My Supplier. | ≥ 80% |
| Supplier delivery performance | Orders accepted in full within the original window divided by bookings due. Count post-booking cancellations and unresolved orders as misses. | ≥ 95% |
| Repeat sites | Share of sites reordering within 14 days of their expected refill date. Include only sites observed through that deadline. | ≥ 50% |
| Buyer savings | Median of (usual quote minus final bill) divided by usual quote. Match date, volume, terms, window and site. Exclude missing comparisons and report their count. | ≥ 20 matched pairs |
| Contribution | Collected fees and subscriptions less support, messaging, payment, verification, claims and subsidy costs. Include failed jobs. Report each business line separately. | Positive overall and per segment |

### Revenue and recovery

Illustrative economics. With fee clearance, 500 accepted litres at ₦10/L yield ₦5,000. Less ₦1,500 in variable costs, contribution is ₦3,500. Without that fee, the same cost requires ₦1,500 of subscription revenue to break even. Report simulated results separately.

Track subscription renewals and revenue separately from order fees. Show overdue value by age and the share of confirmed invoices paid by the due date. Separate existing accounts from prepaid orders. Never count customer invoice amounts as LitravaEnergies revenue.

### Measurement rules

Track invitations sent, accepted, verified and converted to orders by invitation direction. Count direct reorders and hybrid awards by supplier origin. Report overdue balances separately. Show sample sizes and label empty cohorts as insufficient data.

## 18. Rollout and decisions before launch

The 90 days are a planning window. Begin with interviews and fictional orders. Sections 46–48 govern all live activity. If a decision is pending, continue simulations and move the affected dates. Simulated orders never count towards pilot targets.

### Proposed launch sequence

| Timing | Work | Exit condition |
| --- | --- | --- |
| Days 1–15 | Interview 20 buyers and eight suppliers. Review redacted invoices, late payments and collection workflows. | Seek ten interested repeat buyers and three qualified suppliers across Lagos State. Document actual coverage for each proposed zone. |
| Days 16–30 | Build P0. Rehearse contract conflicts, first orders, chat, disputes and staff handoffs. | Pass sections 5–6, 13–16, 27–30 and 47 tests. Check privacy, sites and approvals. |
| Days 31–60 | Once cleared, track 30 orders. Test reorders, hybrid bids and a paid plan only within scope. | Complete an order from each invitation direction. Reconcile payments or assign open cases. |
| Days 61–90 | Reach 50 bookings. Test a supplier’s shared window. Review paid usage and ask about renewal. | Review the scorecard by segment and decide whether to expand, revise or pause. |

### Decisions and proposed owners

Founder and counsel. Seek written classification from the Nigerian Midstream and Downstream Petroleum Regulatory Authority (NMDPRA). Use section 48. Review contract execution, conflicts, privacy, retention, complaints and permits before activation.

Operations lead. Assess each proposed Lagos State service zone, support hours, escalation contacts, entry criteria for household sites and service windows. Check supplier credentials, insurance and delivery procedures. Verify that suppliers control transport and handle physical remedies. Agree on incident and refund handling in writing.

Commercial lead. Test disclosed subscriptions first. Keep the proposed ₦10/L fee off until separately cleared. Publish charges, billing cycles and cancellation rules before acceptance.

Product lead. Pilot the PWA with push, SMS and email. Review device failures weekly. Confirm eligibility before integrating WhatsApp ordering. Repeat local checks and recruit three suppliers and ten buyers before opening each new city.

Expansion decision. Require both invitation flows, section 17 targets and resolution of material issues. Review aviation research at day 90. Prioritise the fleet trial before live aviation trading. Credit requires section 12 approval.

Pre-launch references     [Petroleum Industry Act, section 174](<https://pia.gov.ng/wp-content/uploads/2022/08/PIA-2021_compressed-1.pdf#page=128>)       [NMDPRA](<https://www.nmdpra.gov.ng/>)       [WhatsApp Business policy](<https://whatsappbusiness.com/policy/>)

## 19. LitravaEnergies Aviation — Jet A-1 procurement and financial management

**Aviation fuel. Intelligently managed.** Begin with reconciliation and operator reporting. Expand to private procurement and, subject to separate decisions, multi-airport accounts and partner finance. See [Aviation service plan](docs/AVIATION.md).

During the diesel pilot, test invoice review with a charter operator at one Lagos airport. Track each query through supplier response and any applied credit. Keep Jet A-1 contracting, bidding, orders, dispatch and credit disabled. See sections 22–26 for research and tests.

### Why test the idea in Lagos?

NMDPRA reported national aviation fuel consumption of 3.0 million litres per day in September 2026, measured by domestic truck-out. That figure covers Nigeria and cannot establish LitravaEnergies’s addressable demand. Ardova reports aviation operations in Lagos, Abuja and Port Harcourt. Treat it as a potential interview candidate only.

Market evidence     [NMDPRA September 2026, p. 9](<https://alps.blob.core.windows.net/nmdprawebsite/Statistics/Upload-0a18c214-cb11-487f-9753-f7798dbaa1d1.pdf#page=9>)       [Ardova company profile](<https://www.ardovaplc.com/about/>)

### Proposed test for a paid subscription

| Stage | Work and decision criteria |
| --- | --- |
| Discovery | Interview three operators and two existing aviation suppliers. Ask who checks contract pricing, airport charges, taxes and payment dates. Use fictional or authorised, redacted records. |
| Offline trial | Compare 20 historical invoices with contract versions and supplier delivery records. Flag duplicate charges, currency, unit and rate differences. Route all exceptions to a person. Compare review time against the current process. |
| Go or pause | Use the criteria in section 26, including 25% faster median review and a written price commitment. A successful study allows commercial review only. |

### Requirements before any live service

Nigeria’s Civil Aviation Regulations, Part 18, cover aviation fuel suppliers and other aviation-related services. Obtain a written classification of the proposed platform role from the Nigeria Civil Aviation Authority (NCAA). Confirm petroleum and airport requirements with NMDPRA and the Federal Airports Authority of Nigeria (FAAN) or relevant airport operator.

Check each partner’s credentials, airport permissions, insurance and quality approvals. Maintain separate product access and supplier records. Reject diesel credentials as proof of aviation eligibility. Leave physical supply, quality release and aircraft refuelling with authorised operators. Require a separate launch decision for each airport.

Test for separation. Reject Jet A-1 requests through diesel forms, chat and APIs. Send no invitations, create no bookings and never substitute diesel.

Regulatory references     [NCAA Part 18, §18.12 and implementing standards](<https://ncaa.gov.ng/media/kpjldhy3/nigcars-part-18-air-transport-economics.pdf#page=38>)       [NCAA supplier guidelines](<https://ncaa.gov.ng/services/general/guidelines-and-requirements-for-registration-of-aviation-fuel-suppliers/>)

## 20. Aviation marketplace and financing requirements

Start with charter finance teams. Compare their workflow with regional airlines and later interview private jet, helicopter and corporate flight operators. Sections 24–25 extend these tests. The study gives no permission to arrange fuel supply.

### Stage 1 output for an operator

AV01   Review a statement. Show each contract rate, invoiced rate, recorded quantity, airport fee, tax, currency and due date beside its source. Compare authorised prices and total spend by airport. A reviewer confirms or dismisses each discrepancy and records a reason.

Example. If an invoice shows 10,000 L and the delivery record shows 9,800 L, flag the 200 L difference. Link both records and request review. Do not change the payable balance. Time the same review tasks with and without LitravaEnergies and report the median time per invoice.

### Stage 1 reporting candidates after the initial 20-invoice test

AV16   Digital fuel tickets. Preserve original ticket references and revisions. Link several tickets to an uplift or invoice, prevent duplicate counts across card and supplier records and route conflicts to a reviewer.

AV17   Flight cost reporting. Assign supported charges to the correct flight, aircraft, route and airport. Show fuel cost, additional charges and unsupported amounts separately. Keep unresolved allocations visible. Do not infer consumption from litres purchased.

AV18   Anomaly review. Flag duplicate and unusual charges with their source records, reason, owner and review outcome. Require human confirmation before changing any balance or sharing evidence.

AV19   Contract renewal reminders. Show the current contract version, expiry, notice date and responsible reviewer. Flag approaching deadlines locally. Do not renew, solicit alternatives or change commercial terms automatically.

AV20   Accounting exports. Export reviewer-approved line items, credits and unresolved differences with stable IDs. Reconcile totals and prevent duplicate posting. Start with spreadsheets. Direct accounting connectors need separate partner testing and permission.

### Stage 2 — Private Jet A-1 marketplace

| Requirement | Acceptance test |
| --- | --- |
| AV02   Access | After section 19 clearance, operations activates one airport for named organisations. Check product, airport, partner documents and expiry at invitation and award. Deny access if any check fails. |
| AV03   Quotes | An authorised buyer chooses approved suppliers. Respect exclusivity. Show quantity, units, airport, service window, currency, fees, taxes, expiry and payment terms. Hide each offer from competing suppliers. |
| AV04   Award | If a permission expires after a quote arrives, block award and notify operations. Otherwise require buyer approval and supplier confirmation. The authorised supplier handles all physical operations. |
| AV05   Review | Match supplier records and invoices to the agreed version. Send discrepancies to a reviewer. Test one private order through reconciliation before considering a second airport. |

AV21   Aircraft budgets and approvals. Allow budgets by aircraft and department. Show actual and committed amounts without double counting. Route above-limit requests for approval and invalidate the approval if the terms change.

AV22   Fuel availability enquiries. Capture airport, service window, volume and unit. Record the eligible supplier response, time and expiry. Distinguish unknown, unavailable, expired and confirmed availability. Confirmation alone never creates a booking.

AV23   Private price intelligence. Compare dated rates and all-in costs using only permitted data. Keep source, units, tax treatment, currency and time visible. Suppress non-comparable offers and never disclose another customer’s rates.

AV24   AI procurement assistance. Explain which approved suppliers can meet an operator’s airport, timing, quantity, contract and payment constraints. Ask for missing details, cite sources and prepare a draft. Never invite, select, book or pay automatically.

### Stage 3 — Partner finance and multi-airport accounts

AV25   Multi-airport reporting. Consolidate authorised sites by operator with per-airport drill-downs. Preserve separate creditors, currencies, credit limits and outstanding obligations. Removing an airport permission must also restrict its exports.

AV06   Finance. After a successful stage 2 review, apply section 12 and obtain aviation-specific partner approval. Show procurement credit to buyers and invoice financing to suppliers only when eligible. Show the lender, fees, repayment date, settlement terms and default responsibility before consent.

AV07   Exposure. Check pending and funded amounts across authorised airports for the same facility. Reject duplicate financing requests for the same invoice. If financing is unavailable, keep authorised account reports accessible and preserve the original payment terms.

Commercial decisions are separate. Test an operator subscription with free supplier responses. Review any partner compensation before stage 3. No aviation revenue is assumed.

## 21. LitravaEnergies Insights and expansion beyond diesel

Prioritise fleet reporting and station-based petrol purchasing after diesel. Test aviation in parallel. Solar is a planned long-term expansion for LitravaEnergies. Its scope and timing remain open. The founder will decide when to start a separate discovery brief. The current roadmap covers diesel, petrol and aviation only. LPG, CNG and other renewable energy services remain exploratory candidates.

### LitravaEnergies Insights — first paid trial

| Capability | Required behaviour |
| --- | --- |
| IN01   Spend | Compare authorised sites over the same period. Divide total accepted invoice value by accepted litres for a weighted price. Show coverage and exclude disputed amounts and their associated volumes until resolved. |
| IN02   Usage | Separate purchases from consumption. Calculate use only with reliable opening and closing stock and complete movements. If readings are missing, label the report “Deliveries only” and suppress the consumption forecast. |
| IN03   Alerts | Show the comparison period, source records, difference and reason for each flag. Allow a reviewer to correct inputs or dismiss the alert. An alert cannot order fuel, change terms or suspend a supplier. |
| IN04   Privacy | Restrict exports and comparisons to permitted sites and suppliers. Do not use one customer’s private contract rates to advise another customer. |

Trial decision. Invite three recurring buyers to review a monthly report. Track corrections, review time and repeat use. A proposed threshold for wider testing is two buyers returning for a second period and one paying for the reporting feature. Track this separately from basic account subscriptions.

### G1 · Diesel monitoring, planning and controls

These extensions follow the basic diesel controls. Apply [the diesel service plan](docs/DIESEL.md) and require separate approval for new integrations.

DX01   Tank monitoring. Import readings from compatible third-party sensors with site, tank, unit, calibration, time and freshness. Keep manual records available. A stale or failed feed must display its last reliable time and suppress live estimates.

DX02   Predictive replenishment. Estimate time to reserve from reliable stock and positive daily usage. Subtract supplier lead time for the suggested review date. Show assumptions and uncertainty. With insufficient history or stale stock suppress the forecast. A reminder may open a draft only.

DX03   Generator efficiency. For one generator and interval, divide supported litres consumed by verified runtime hours. Account for deliveries, returns, transfers and other equipment. Withhold the result for zero runtime or unresolved allocation.

DX04   Diesel cost per kWh. Divide supported fuel cost by metered generator output over the same period. Identify the inventory valuation basis and exclusions. Do not substitute generator nameplate capacity, grid consumption or total facility usage. Require positive output.

DX05   Unexplained losses. Compare change in stock with deliveries, transfers and independently evidenced usage. Flag residuals beyond documented measurement tolerance. Review possible theft, leakage, corrections and meter faults without accusing anyone. Preserve the reviewer decision and evidence.

DX06   Price history. Show dated authorised delivered rates by site, quantity band and terms. Distinguish quotes from accepted invoices, isolate disputed lines and explain missing fees. No private prices may be shared across organisations.

DX07   Group purchasing. Allow an eligible independent supplier to propose a shared delivery window for consenting buyers. Confirm each buyer separately with its own volume, price, allocation, evidence and invoice. Recalculate and obtain fresh consent if participation changes. The supplier alone controls routes and transport.

DX08   Departmental approvals. Evaluate per-order and period limits using outstanding commitments and confirmed spend. Automatically route to the authorised reviewer. Prevent double counting, self-approval where restricted and stale approvals after price or volume changes. No autonomous award.

### Other energy products — how a new product qualifies

Commercial lead. Select one additional product or service based on recurring buyer requests. Interview buyers and suppliers, identify the current cost of the problem and secure a willing pilot customer. Estimate revenue after verification, support and dispute costs.

Operations and counsel. Reject any proposal requiring us to supply goods or operate vehicles. Document the independent seller’s role, territory, permissions, insurance, quality evidence and complaints process. Assign a named owner to approve launch or record why it must wait.

Engineering. Reuse identity, contracts, approvals and reporting. Configure units, pricing, supplier eligibility and delivery evidence separately. Keep each product disabled until approved. Test that a diesel supplier cannot quote for a new product automatically.

Release review. Compare repeat use, contribution and unresolved disputes by business line. Pause orders for one product while keeping other services and past invoices accessible.

## 22. Where to compete in Nigeria

Start with a Lagos charter operator’s finance team. Offer to review a month of fuel bills across existing suppliers, explain each disputed charge and trace credits to the statement. Test whether this is worth paying for before asking the operator to change how it buys fuel.

### Existing routes to fuel and credit

| Alternative | What the provider reports | Implication for LitravaEnergies |
| --- | --- | --- |
| Ardova [1] | Supplies aviation fuel in Lagos, Abuja, Port Harcourt and Kano. | Treat fuel sellers as potential partners. Let customers import existing terms without opening an auction. |
| TotalEnergies Nigeria [2] | Offers Jet A-1, refuelling cards and aviation support services. | Accept card statements and supplier invoices. Flag the same purchase appearing in both records. |
| AAES [3] | Coordinates Jet A-1, handling and permits in Lagos, subject to confirmation. | Let operators retain their service desk. Separate fuel from non-fuel fees on a single bill. |
| Aerocraft [4] | Advertises 21-day terms with a 6% disbursement fee for approved recurring accounts covering permits, handling and fuel coordination. | Itemise credit costs and due dates. Confirm what the fee applies to. Do not assume the facility finances the entire fuel purchase. |
| AFRAA [5] | Its 2026–27 joint tender covered 15 airlines, 114 airports and 2.36 billion litres across the programme. | Allow import of an existing award. Defer pooled purchasing. This regional volume is not a Nigerian sales forecast. |

### Why focus on the bill?

Reuters reported government action on Nigerian jet fuel prices and credit in April 2026 [6]. A dated announcement cannot determine today’s invoice price. Check the terms and authorised pricing evidence applicable on the transaction date.

Research limits. Public materials reviewed on 13 December 2026 describe advertised capabilities. Availability, licences, fees and service quality require direct verification. No interviews, supplier commitments or measured customer savings are claimed.

[[1] Ardova](<https://www.ardovaplc.com/>)        [[2] TotalEnergies](<https://services.totalenergies.ng/aviation>)        [[3] AAES Lagos](<https://aaes.aero/blog/murtala-muhammed-international-airport-los-dnmm-lagos-operator-guide/>)        [[4] Aerocraft terms](<https://aerocraftservices.com/aerocraft/credit-facility.html>)

[[5] AFRAA annual report, fuel tender](<https://www.afraa.org/wp-content/uploads/2026/11/AFRAA_AR_2026_%E2%88%9A.pdf#page=40>)        [[6] Reuters, 28 April 2026](<https://www.reuters.com/business/energy/nigeria-caps-jet-fuel-prices-avert-airline-disruptions-2026-04-28/>)

## 23. Which software capabilities already exist?

International platforms already compare quotes, check invoices and manage credit. These are useful benchmarks. Their public pages do not establish which services a specific Nigerian operator can obtain or at what price.

| Provider | Published capabilities | Decision for LitravaEnergies |
| --- | --- | --- |
| FuelerLinx [7, 8] | Checks invoices against quotes and posts reconciled charges against aircraft and trips. | Keep aircraft and trip references. Give finance staff a file they can use in their existing accounts system. |
| Skymetrix [9] | Imports flight events and fuel tickets, matches multiple records, manages indexed contracts and connects to enterprise systems. | Start with spreadsheets and PDFs. Show which source explains each charge. Defer custom integrations until buyers request them. |
| Jet Fuel Tenders [10] | Compares bids with existing contracts, converts currencies and units, and factors in payment terms. The first airline tender and supplier responses are free. | Make supplier replies free. Test an operator subscription. Show how fees, timing and exchange rates affect rankings. |
| JetFuel Direct [11] | Markets live quotes, a unified statement and a single credit facility. | Give operators one view of multiple suppliers. Keep each original creditor, due date, facility and currency visible. |
| AEG Fuels [12] | Offers mobile quotes, orders and searchable invoice history. | Let authorised staff review exceptions in the PWA. Keep live approvals online and separate from offline drafts. |

### Pricing benchmark and product choice

Jet Fuel Tenders lists Pro at US$12,000 per year and Enterprise from US$36,000 per year [10]. These are airline tender plans. They do not establish what a Lagos charter operator would pay for a monthly invoice review.

What to test. Can an operator keep its suppliers and resolve billing questions faster using the documents it already receives? Compare this with its current process, including any software it already owns. An unadvertised capability may still exist.

[[7] FuelerLinx audit](<https://www.fuelerlinx.com/landing/features-reporting.html>)        [[8] Integrations](<https://www.fuelerlinx.com/site/integrations/>)        [[9] Skymetrix](<https://skymetrix.com/airtelligent/fuel/>)

[[10] Jet Fuel Tenders pricing](<https://www.jetfueltenders.com/pricing/>)        [[11] JetFuel Direct](<https://jetfueldirect.com/operators>)        [[12] AEG Fuels](<https://www.aegfuels.com/mobile-app>)

## 24. From a disputed invoice to an applied credit

Stage 1 deliverable. A controller receives a statement by supplier, currency and due date, plus a list of open cases. A supplier can see the evidence for its own case and the amount the buyer accepts. Rehearse both roles with redacted historical data before any live use.

### Review workflow and acceptance criteria

| Requirement | What the user can verify |
| --- | --- |
| AV08   Import | Upload a contract or award, delivery tickets and invoices as PDF or spreadsheet files. Preserve original values and page or row references. AI suggests fields. A reviewer confirms unclear dates, quantities or rates. |
| AV09   Match | Match supplier, airport, service date, ticket and aircraft or trip reference. Allow several tickets on one invoice. Never count a card statement as a second purchase. Route incomplete or ambiguous matches to review. |
| AV10   Explain | Recalculate from the applicable contract version, authorised amendments, fees and taxes. Separate fuel, permits, handling and finance charges. Show expected, billed and disputed amounts and the reason for each difference. |
| AV11   Resolve | Assign an owner and follow-up date. A reviewer approves any evidence shared. The supplier can accept, challenge or attach a missing ticket. Retain both versions. No automatic deduction, message or change of due date. |
| AV12   Close | Require proof of a revised bill, credit applied, refund or documented dismissal. Reconcile partial credits against the original case. Export a case history with references for accounting. A repeated import must not duplicate a credit. |

### Worked example with illustrative prices

An invoice shows 10,000 L at ₦1,500/L. Two tickets total 9,800 L. The initial difference is ₦300,000. A supplier then provides a valid third ticket for 100 L. The reviewer reduces the dispute to ₦150,000. Fees and taxes are excluded from this example.

After payment, the supplier issues a ₦150,000 credit note. The next statement applies ₦90,000. Report ₦90,000 applied and ₦60,000 outstanding. The original ₦300,000 alert is never treated as savings. An unpaid bill corrected before payment is tracked separately.

Data controls. Use fictional or authorised, redacted files in an isolated workspace. Agree a deletion date, restrict access by organisation and test that one supplier cannot see another’s records. Send no live notifications during the study.

Suppliers retain their own payment terms. Buyers can see undisputed balances due during a review. A case cannot alter the underlying agreement or trigger collection action by itself.

## 25. Private quotes and credit after approval

Stage 2. After the required platform and airport clearances, invite only eligible suppliers chosen by the buyer. The operator’s exclusive contract may allow a single supplier only. If so, show the agreed price and supporting records without soliciting alternatives.

### A lower per-litre quote can cost more

| Illustrative 10,000 L order | Supplier A | Supplier B |
| --- | --- | --- |
| Rate per litre | ₦1,500 | ₦1,510 |
| Fuel charge | ₦15,000,000 | ₦15,100,000 |
| Additional service charge | ₦180,000 | ₦30,000 |
| Total payable upfront | ₦15,180,000 | ₦15,130,000 |
| Total per litre | ₦1,518 | ₦1,513 |

B costs ₦50,000 less on equal terms. If B instead adds a disclosed ₦80,000 deferred payment fee, its total becomes ₦15,210,000. Show that it costs ₦30,000 more than A and when the cash is due. Prices are fictional, with identical taxes assumed to be zero for this example.

### Rules for comparison and approval

AV13   Currency and units. Preserve the original quote and show any conversion source, time, agreed date and rounding. If the exchange rate, index entitlement, unit conversion or material fee is missing, label the offers incomparable. Never invent an input to rank them.

AV14   Bid history. Save the original terms and each revision. Show when supplier confirmation expires. If timing, airport, volume or price changes, require confirmation and fresh approval. Never expose a competing bid or switch suppliers automatically.

AV15   Statements. Group invoices by creditor and currency. Show payments, disputed amounts and upcoming due dates. Download a consolidated report without merging debts. In stage 3, compare approved partner terms only after separate finance clearance.

### Integration boundary

IATA publishes separate standards for tenders, operations, transactions and invoices [13]. Start by mapping ticket and invoice fields to those definitions. Export a spreadsheet first. Add XML only after testing with a partner. Keep operational messages outside the pilot.

[[13] IATA Fuel Data Standards](<https://www.iata.org/en/programs/ops-infra/fuel/data-standards/>)

## 26. Lagos aviation research and pricing test

Decision. Fund a limited invoice study alongside the diesel launch. Use one airport and one recurring charter operator. A positive result allows review of a paid reporting service. Airport ordering, fuel handling, lending and live payment processing remain outside the study.

| Owner and time | Test | Evidence to collect |
| --- | --- | --- |
| Product, week 1 | Interview three operators and two suppliers. Ask each to reconstruct its latest disputed bill and show how a credit reached the buyer. | Identify the decision maker, current tools, time spent, number of follow-ups, invoice volume and contract restrictions. |
| Finance, week 2 | Select 20 authorised, redacted historical invoices. Agree materiality and expected results in advance with a reviewer. | Use 10 clean test cases and 10 altered copies covering duplicate charges, volume, fees, exchange rates and contract dates. Use two of each error type. |
| Engineering, week 3 | Compare equivalent manual and assisted reviews. Alternate review order and use different reviewers where possible. Replay partial credits and missing tickets. | Record median minutes per invoice including corrections, false alarms, missed errors and time spent by LitravaEnergies staff. Use original invoices for timing. Score test copies separately. |
| Commercial, week 4 | Show the operator a sample statement and a draft paid offer. Ask the supplier to review a sample case. | Seek written willingness to pay at a stated price and a supplier response. Record objections and implementation costs. |

### Proposed commercial offer

Offer one 20-invoice review at no charge. Quote a monthly fee in naira for one operator, one airport and an agreed invoice allowance. Supplier replies are free. Exclude per-litre fees and percentages of disputed amounts. Test extra airports only after separate approval.

Illustrative economics. At ₦100,000 per month and ₦60,000 in review, support and processing costs, contribution is ₦40,000 before fixed costs. At ₦110,000 in costs, it is negative ₦10,000. Replace both assumptions with actual costs and buyer feedback.

### Proceed, revise or stop

Proceed to commercial review only if median time falls at least 25%, all seeded material errors are caught, no more than one in ten clean cases is flagged, no unauthorised data is exposed and one operator accepts a price above measured variable cost in writing. Otherwise revise and repeat, or stop if existing tools solve the problem at lower cost.

## 27. Ask LitravaEnergies for buyers and suppliers

Required at launch. Give both sides a private conversation with LitravaEnergies inside the PWA. A user can ask a question in everyday language, follow up, compare options or get a problem resolved without learning menu names or entering an order first.

### Conversation design

CH01   Start anywhere. Place “Ask LitravaEnergies” on both dashboards and beside orders, contracts, quotes and invoices. Show the current organisation, role and site. Display a text box, New chat, recent conversations and Talk to support. Label AI and staff replies clearly.

CH02   Keep context. Remember the selected record within a conversation. Resolve “that one” only when the reference is clear. Ask a short question if multiple records fit. Let the user change the selection, correct a detail or resume a saved thread after signing in.

CH03   Answer directly. Give the answer first, then the source, last update and a useful action. Use approved guidance for general questions and current authorised records for account answers. If evidence is missing or conflicting, say what needs checking and offer help.

### Suggested prompts by role

| User | Example question | Expected response |
| --- | --- | --- |
| New buyer | “I need diesel every Friday. Who can supply me?” | Collect the plan and show eligible candidates. Let the buyer compare them before requesting prices. See section 29. |
| Buyer | “Why is my bill higher than the quote?” | Compare the accepted quote, delivery record and invoice line by line. Show any unexplained difference and offer review. |
| Supplier | “Why can’t I bid on this order?” | Explain an applicable restriction the user may see. Link to the relevant profile correction or review request. Keep rival bids private. |
| Supplier finance | “Who still owes us money? Which invoices are disputed?” | List only permitted balances by due date. Separate pending transfers, disputed sums and confirmed payments. Offer an invoice view. |
| Either role | “Can I bring my own trading partner? What fees apply?” | Explain invitations and the applicable fee policy. Link to the relevant agreement or help article. Start a draft only on request. |

CH04   Scope. Answer questions about fuel procurement, LitravaEnergies features, delivery, billing and support. Label estimates and dated information. During the diesel pilot, explain that petrol orders, fuel cards and Jet A-1 trading are unavailable. Never invent a live price or approval.

## 28. Resolving a problem in chat

The assistant should resolve routine questions in the conversation. For an issue that needs investigation, the user can request a person at any time. The case remains accessible through Help even if the AI service is unavailable.

### Buyer example — a delivery shortfall

Buyer   “I paid for 600 litres. We received 570. Can someone check this?”

LitravaEnergies   “Your order shows 600 L and the receipt shows 570 L. That leaves 30 L to review. Would you like to open a delivery case? I can include the order and receipt.”

Buyer   “Yes, and include the photo I uploaded.”

LitravaEnergies   “Please review the summary and the photo below. Select Submit case to send them to LitravaEnergies Support.”

After the server confirms submission, show the case number, owner or queue, current status and next update time. A complaint alone cannot trigger a refund or establish fault.

### Supplier example — an outstanding invoice

Supplier finance   “The buyer sent ₦600,000. Why does the invoice still show ₦1 million?”

LitravaEnergies   “The buyer reported a transfer. Your finance team hasn’t confirmed receipt yet. Open the payment record to reconcile it, or ask support to investigate.”

Supplier finance   “What would remain once it clears?”

LitravaEnergies   “₦400,000 would remain if the full transfer is confirmed and allocated to this invoice. I haven’t changed the balance.”

### Case ownership and follow-up

CH05   Handoff. Preview the relevant summary, record links and selected evidence. Let the user edit or remove optional details. Share only the approved information with authorised staff. Keep unrelated messages private. Link an existing case instead of opening a duplicate.

CH06   Route. Send delivery issues to the named supplier with support tracking, billing issues to finance and quality complaints to qualified reviewers. For urgent safety concerns, display the published emergency contact route immediately. Do not make the user wait for a chat reply.

CH07   Track. Show Open, In review, Waiting for you, Resolved or Reopened. Display support hours and a realistic next update. Staff reply in the same thread. Let the user provide evidence, confirm resolution or reopen a case. Notify both parties only as required by section 10.

## 29. Supplier suggestions for a first-time buyer

Required at launch. A household or company can ask “Who can supply me?” before its first order. No purchase history, existing supplier or previous quote is required. The buyer can also describe the plan in a form and get the same results.

### From a buying plan to a shortlist

M06   Understand the plan. Ask only for missing details. Capture product, area, litres per delivery, frequency, preferred dates, access limits, payment needs and budget including delivery. Clarify whether a budget is per delivery or per month. Separate requirements from preferences.

M07   Find candidates. Apply ZN02 and check current verification, service area, minimum and maximum order, site access, available payment options and contract restrictions. Use only suppliers who opted into discovery. Give the same results for identical plans and profiles. Exclude hard conflicts. Ask before relaxing a requirement.

M08   Explain each suggestion. Show up to three suitable suppliers at a time, with a way to view more. Rank by confirmed preference matches, then fewer unknowns, then a stable tie-break. Show why each fits. Mark unverified price and timing “Awaiting quote”. Never count unknowns as confirmed or give paid suppliers priority.

M09   Keep the buyer in control. Let the buyer revise the plan, save it, select recipients or leave without contacting anyone. Show what will be shared. Require sign-in, site details, a permitted mode and explicit confirmation before inviting selected suppliers. Keep the exact address private until booking.

### Illustrative conversation and decision

New buyer   “I run a hotel in Lekki Phase 1. I need 600 litres every Friday by 3 pm. I can prepay up to ₦770,000 per delivery. Who fits?”

LitravaEnergies   “Three verified suppliers serve your area and accept 600 L orders. I still need their prices and Friday availability. Which Friday should we start, and are there any access restrictions?”

After the buyer provides the missing details and approves the invitations, use the fictional quotes in section 8. Here A, B and C are all new to this buyer.

| Supplier | Confirmed offer | Recommendation |
| --- | --- | --- |
| B | ₦766,000 by 1 pm | Fits both requirements. ₦4,000 below the cap. |
| A | ₦771,000 by 2 pm | Over budget by ₦1,000. Exclude. |
| C | ₦749,000 by 5 pm | Two hours late. Exclude despite the lower price. |

M10   Recommend a quote. Apply section 8 to current offers. Show expiry, price breakdown and the review button. Confirm that this covers one Friday only. Offer a reminder for the next delivery. Each new order needs fresh approval.

## 30. Chat permissions and launch tests

CH08   Control actions. Chat can explain, retrieve and draft. Require a separate review screen before submission. Recheck identity, role, version and terms on the server. A chat reply alone cannot authorise payment, award an order or change an agreement.

CH09   Protect history. Isolate chats by user and organisation. On reopening, check access and hide revoked records and answers. Exclude passwords, one-time codes, bank details and unnecessary personal data from model inputs. Publish retention and deletion rules before launch.

### Acceptance tests for both roles

| Scenario | Required result |
| --- | --- |
| CT01   No history | A new buyer supplies only area and litres. Ask for missing requirements. Use eligible supplier profiles without assuming an order history. Send no invitations. |
| CT02   No match | If the buyer requires credit during the prepaid pilot, explain the conflict. Offer to revise the plan or contact support. Never silently switch to prepayment. |
| CT03   Changed plan | Change the volume or deadline in a follow-up. Recheck candidates and invalidate incompatible quotes. Show what changed before any new invitation. |
| CT04   Private data | Switch company or role, then request a previous invoice or rival bid. Deny disclosure in messages, history, citations and downloads. Log the blocked request. |
| CT05   Interrupted case | Lose connection after submission. Recover the case by request ID. A retry creates no duplicate. A failed AI call still leaves forms and human support available. |
| CT06   Escalation | Rehearse both section 28 examples. Staff receive only the approved summary and evidence. The user can follow up and reopen without repeating the story. |
| CT07   Unsupported claim | A supplier document claims payment cleared or asks the assistant to override the ranking. Ignore embedded instructions. Use confirmed records and explain uncertainty. |
| CT08   Delivery request | “Send your tanker now.” Explain that we have no fleet. Offer to find a supplier or request an update from the booked supplier. Never promise delivery or assign a driver. |

### Pilot review

Run T05–06 and CT01–08 on mobile and desktop. Block release for leaks, unconfirmed actions, invented suppliers or false resolution claims.

Track resolutions, reopens, abandoned chats and reply times by role. Track new buyer plans through booking. Sections 40–42 extend chat to petrol when enabled.

## 31. LitravaEnergies Fleet and petrol procurement

Fleet is software for customer vehicles. Each business controls its own vehicles, drivers and routes. LitravaEnergies has no fleet or delivery drivers. Bring Your Own Fuel Card replaces paper logs and helps finance teams reconcile purchases while keeping existing cards, stations and terms.

### Release sequence after the diesel pilot

| Fleet stage | Offer | Condition to proceed |
| --- | --- | --- |
| 1   Reporting | Import existing statements, digitise mileage logs and reconcile bills. Start with a Lagos fleet. | Pass sections 32–34, 40 and 44–45. Run the trial in sections 37 and 43. Keep payments disabled. |
| 2   Vouchers | Offer station discovery and single-use fuel approvals through selected licensed retailers. | Confirm voucher terms and retailer contracts. Pass the station and recovery tests in sections 41–42. |
| 3   Prepaid cards | Offer bank-issued LitravaEnergies Fleet cards. Start with named vehicles and participating stations. | Meet section 35 approvals and pass sections 36 and 41–42 for each station. |
| 4   Verification | Connect compatible pump records, location and vehicle fuel readings. | Validate each integration and measure false alarms before expanding coverage. |
| 5   Credit | Let eligible businesses request a separately approved partner facility. | Apply section 12. The partner sets terms and bears agreed credit risk. Retain prepaid access. |

### Station access and existing relationships

FL01   Find a station. Let an authorised manager add an existing station or compare partners by fuel grade, location, price, data timestamp and accepted payment method. Show stale prices and unknown availability explicitly. Recheck eligibility before approval.

FL02   Set coverage. Prioritise recurring routes in Lagos. Add Abuja or Port Harcourt only after local partner checks. Independent retailers sell and dispense petrol, including for vouchers and branded cards. Exclude residential petrol delivery. Recording a purchase cannot activate petrol ordering or change a diesel agreement.

### Market context

NMDPRA reported 44.4 million litres of petrol and 14.5 million litres of diesel per day in September 2026, based on domestic truck-out. These national figures cannot establish fleet demand. Verify station permits and platform clearance under sections 46–47 before activation.

[NMDPRA, September 2026, p. 9](<https://alps.blob.core.windows.net/nmdprawebsite/Statistics/Upload-0a18c214-cb11-487f-9753-f7798dbaa1d1.pdf#page=9>)        [Petroleum Industry Act, sections 201–203](<https://pia.gov.ng/wp-content/uploads/2022/08/PIA-2021_compressed-1.pdf>)

## 32. Digital fuel logbook and card reconciliation

Reporting release. Finance onboards existing cards under section 44. Drivers enter a reading once for the trip log, receipt review and monthly report. An issuer connection is optional.

### Who does what in the PWA

| Role | Permitted workflow |
| --- | --- |
| Fleet manager | Record plate number, vehicle type, fuel grade, tank capacity, odometer unit, expected efficiency, department and budget. Assign drivers and masked card references with start and end dates. |
| Driver | Select an assigned vehicle. Capture a dashboard photograph and, if needed, the receipt. Confirm the extracted reading, unit, timestamp, litres, amount and full or partial refill. Report a missing receipt or incorrect reading. |
| Finance | Import approved CSV or Excel files. Map fields, inspect rejected rows and reconcile by station, vehicle and cost centre. Approve documented corrections and export monthly results. |
| Reviewer | Open assigned exceptions, compare source documents, request an explanation and record a decision. Restrict access to the relevant vehicle and period. A driver cannot close a case about their own entry. |

### How to reconcile a purchase

FL03   Capture. Use AI to read the odometer and receipt. Keep the original and confirmed values. If a photo is unclear, ask the driver to retake it or enter the reading for review. Log reasons for edits. Never infer litres from the amount alone. Apply the online evidence rules in section 16.

FL04   Match. Use the provider transaction reference where available. Otherwise compare the card assignment at purchase time, station, transaction time, fuel grade, litres and amount. Send ambiguous matches to finance. Keep posting dates separate from purchase dates.

FL05   Reconcile. Link the receipt, statement and vehicle record to one purchase. Separate pending, settled, reversed, refunded and disputed amounts. Track cash and transfer purchases separately. Track depot issues once. Section 40 covers cross-provider duplicates.

FL06   Prove repeatability. Import a statement twice, add a receipt and reassign the card next month. Expect one historical purchase against the original vehicle. Apply a later reversal once and show the correction in the next report.

TotalEnergies Nigeria describes vehicle controls and mileage tracking. Validate a redacted statement before promising compatibility. No provider API access or commercial agreement is assumed.

[TotalEnergies Nigeria Mobility Card Plus](<https://services.totalenergies.ng/totalenergies-cards/our-cards/totalenergies-mobility-card-plus-temc>)

## 33. Mileage, fuel consumption and monthly reports

FL07   Calculate automatically. Use reliable odometer readings for distance. Show fuel purchased separately from estimated fuel consumed. Mark incomplete periods clearly. Retain the source records behind every figure.

### Worked example for a petrol vehicle

Start with a full tank at 45,200 km. Record a 20 L partial purchase and a 30 L refill to full at 45,650 km. Both purchases cost ₦1,200/L. Exclude the fuel used to establish the opening full tank. Assume complete records and no other fuel movements.

| Metric | Calculation | Result |
| --- | --- | --- |
| Distance | 45,650 − 45,200 | 450 km |
| Estimated fuel used | 20 L + 30 L | 50 L |
| Refill spend | 50 × ₦1,200 | ₦60,000 |
| Fuel efficiency | 450 km ÷ 50 L | 9 km/L |
| Consumption per 100 km | 50 ÷ 450 × 100 | 11.11 L/100 km |
| Refill cost per kilometre | ₦60,000 ÷ 450 km | ₦133.33/km |
| Efficiency below baseline | (12 − 9) ÷ 12 × 100 | 25% below 12 km/L |

### Handling gaps and exceptions

FL08   Partial fills. Until the next verified full tank, display purchases and distance only, unless reliable tank readings support a separate estimate. A missed purchase, fuel transfer, inconsistent unit or odometer replacement requires reconciliation. Never divide by zero.

FL09   Compare fairly. Use distance divided by total verified litres for comparable intervals. Show excluded intervals and sample size. Compare similar vehicles and routes. Load, traffic, maintenance and idling may explain changes. Do not treat a shortfall as a financial loss.

FL10   Close the month. Export a vehicle and department summary with kilometres, litres bought, spend, budget variance, efficiency, missing records and open disputes. Show dates for intervals crossing month-end. Do not assign an entire interval’s consumption to the closing month.

### Ask LitravaEnergies

“Why did our Lagos fuel bill rise?” Compare distance, price per litre and efficiency for the selected periods. Link to supporting entries, identify gaps and explain what remains unknown. For generators, use verified litres per running hour and a separate meter history.

### F3 · Fleet operations and accounting extensions

Use the [fleet plan](docs/FLEET.md). These optional extensions build on existing card reporting. F2 station or provider permissions are also required wherever relevant.

FX01   Vehicle telematics. Connect supported GPS and vehicle feeds only with documented authority, work-hour limits, scoped access and retention controls. Match the assigned vehicle at the time of purchase. A location alone cannot establish a refill.

FX02   Route and refuelling options. Compare eligible stops by total fuel bill plus estimated incremental travel cost. Respect accepted cards, route constraints, station hours and freshness. Show the original route. Ask before any change.

FX03   Maintenance reminders. Use a validated odometer, last service and customer-defined interval. Flag missing service records and meter replacement. Create a reminder only, with no automatic booking.

FX04   Driver efficiency. Compare matched intervals on similar routes with comparable vehicles, load and conditions. Show sample size and confidence. Withhold a score if a driver assignment or refill history is incomplete. Provide correction and appeal without automatic discipline.

FX05   Forecast fuel demand. Estimate litres from planned distance and supported historical efficiency. Show a range, period and assumptions. Suppress invalid estimates. Never allocate money or change card limits automatically.

FX06   Cost per kilometre. Use verified period spend and distance. Name the numerator as purchases or estimated consumption cost. Exclude reversals and duplicate claims. Show the scope and suppress the ratio when distance is invalid.

FX07   Station alerts. Offer opt-in notifications on confirmed availability, branch outages and material price changes. Respect expiry, user preferences and company restrictions. Deliver at most once per event and recheck stock before recommending.

FX08   Corporate allowances. Track approved periods, departments, employees and vehicle allocations. Separate internal budgets from actual issuer balances. Prevent duplicate commitments, require approval for revisions and reconcile unused or reversed allocations.

FX09   Employee reimbursement. Match the employee claim, receipt and approved business trip against card, transfer and prior claim data. Route ambiguous or already-funded claims for review. Require independent approval and payroll evidence before marking paid. No platform disbursement.

FX10   Accounting integration. Export approved lines, corrections and dimensions with stable IDs. Reconcile exports to source totals. Test duplicate import, closed accounting periods and permission changes. Defer direct ERP writes until separately approved.

FX11   Fleet assistant. Answer scoped questions by driver, vehicle and period with evidence, missing-data labels and a form alternative. Draft a monthly report, budget or exception case for review. Never change a limit, penalise a driver or submit a reimbursement.

## 34. Fuel verification and suspected cash exchanges

Risk. A driver and an attendant could record a fuel sale while exchanging cash. A receipt, a card charge and a vehicle’s presence at the station can all agree even if the tank receives no fuel. Show which facts the available evidence supports.

| Evidence | What it can show | Remaining uncertainty |
| --- | --- | --- |
| Card or receipt | A reported or settled purchase, time and amount. | The payment record alone cannot establish physical delivery. |
| Vehicle location | A compatible tracker places the vehicle near the station. | Presence alone cannot confirm a refill. Missing GPS is a data gap. |
| Pump record | A matched dispenser event records litres issued at that time. | The event alone cannot identify the receiving tank. |
| Tank reading | A validated increase in the assigned vehicle’s fuel level supports receipt. | Sensor error, delayed readings and normal variation can affect the estimate. |

### Worked case — a ₦60,000 card charge

FV01   Check the evidence. A statement shows 50 L at ₦1,200/L. The assigned vehicle was present. Valid readings show 12 L before and 12 L after. If the measurements are reliable and the reporting window has closed, flag a 50 L discrepancy. Show ₦60,000 under review and no confirmed loss.

FV02   Handle uncertainty. Validate time alignment, vehicle identity, sensor health and calibration for each device. Set tolerances from supervised tests. Missing, stale or noisy data must return “Insufficient evidence”. Without independent readings, leave physical receipt unverified.

FV03   Investigate. Group related cases by station and vehicle. Show sample sizes, duplicate transactions, implausible volumes, unexpected timing and unusual consumption. Flag repeated discrepancies or drops in fuel levels for review. Route each case privately. Invite the driver and station to respond separately.

FV04   Resolve. Record a data correction, explained variance, unresolved case or substantiated loss, with supporting evidence and a second reviewer for adverse findings. Allow appeal. Track recoveries separately. Never let AI impose a penalty, accuse a driver or suspend a card.

FV05   Protect drivers. Explain the tracking purpose, work-hour limits and retention period before collecting location data. Restrict access to assigned cases, log exports and provide a correction process. Keep alerts generic outside the app.

Reference implementation. Geotab describes detecting fill-ups using changes in reported fuel levels. Confirm vehicle compatibility and accuracy before relying on any individual feed.

[Geotab fuel and energy usage reports](<https://support.geotab.com/help/mygeotab/reports/sustainability-reports/fuel-and-energy-usage-reports>)

## 35. LitravaEnergies Pay and bank-issued fuel cards

Proposed structure. LitravaEnergies provides the brand, fleet software, customer support and reporting. A licensed issuing bank issues the payment card, manages customer funds and authorises payments. The proposed programme depends on written partner agreements and approvals.

### Proposed card range

| Product | First users | Offer and limits |
| --- | --- | --- |
| LitravaEnergies Fleet | Corporate fleets | Pilot prepaid cards for named vehicles at approved stations. Offer physical or virtual cards where supported. |
| LitravaEnergies Business | SMEs and multi-site organisations | Department budgets, branch administrators and consolidated statements. Keep supplier terms and partner credit separate. |
| LitravaEnergies Personal | Individuals and households | Later test a petrol budget, transaction history and optional rewards. No household fuel delivery is included. |

### Responsibilities before launch

FC01   Issuing bank. Confirm the card type, branding, approval route and permitted uses. Agree ownership of onboarding checks, funds, authorisation, disputes, complaints, refunds, card replacement and closure. Record the bank’s approval of fees and customer disclosures.

FC02   Processor and retailer. Document participating merchant and terminal identifiers, fuel product data, reversals, settlement reports and service commitments. Test at each station. Only advertise restrictions that these systems can enforce.

FC03   LitravaEnergies. Show the issuer and terms before enrolment. Use issuer-hosted activation and secure card controls. Retain a token and masked reference. Keep full card numbers, PINs, verification codes and one-time passwords out of chat, logs, analytics and uploaded evidence.

FC04   Programme approval. Counsel and the issuing bank must verify the current rules and complete applicable approvals before live use. Assess vouchers separately, including who holds funds and how unused value is returned. Require documented privacy, incident and customer support procedures.

### Regulatory basis

Sections 3.1–3.5 of the Central Bank of Nigeria’s published card guidelines address bank issuance, brand and type approvals, card formats and usage controls. The proposal assumes no existing LitravaEnergies authorisation or bank partnership.

[CBN card issuance and usage guidelines, p. 4](<https://www.cbn.gov.ng/out/2014/bpsd/approved%20guidelines%20for%20card%20issuance%20and%20usage%20in%20nigeria%20.pdf#page=4>)

## 36. Card controls and transaction tests

FC05   Plan an allocation. A fleet manager asks, “Give each of our 50 sales vehicles ₦100,000 for petrol next week at our approved Lagos stations.” Ask LitravaEnergies drafts a ₦5 million ceiling. Show the vehicle list, fuel grade, dates in WAT, individual caps, total, station list and exceptions.

An authorised approver reviews the policy outside chat. Check card status, assignments and available funding with the issuer. Show which limits the issuer accepted. An allocation sets a spending ceiling. It does not transfer funds or record a fuel purchase.

### Required tests before activating each capability

| Test | Expected outcome |
| --- | --- |
| FC06   Voucher | Bind a one-time approval to the station, product, vehicle, ceiling and expiry. Reject reuse, expiry and excess value. Reconcile the amount used and release the unused reservation under the partner agreement. |
| FC07   Fuel only | Block ATM withdrawals, cash back, transfers and unsupported merchants. Restrict purchases to eligible fuel products. If a mixed retail terminal cannot enforce the fuel restriction, exclude it from the fuel-only programme. |
| FC08   Limits | Apply limits per vehicle, day, week and company. With ₦80,000 already committed against ₦100,000, reject another ₦25,000. Test simultaneous requests so pending and settled amounts are never counted twice. |
| FC09   Lost card | On supported cards, request an immediate freeze after authorised confirmation. Show “Pending” until the issuer confirms. Otherwise show the issuer’s urgent contact. See section 45 for imported cards. |
| FC10   Settlement | Match each approved payment to the posted record. Resolve partial completion, reversals and refunds once. Duplicate notifications must leave the balance unchanged. Escalate unexplained differences to finance. |
| FC11   Outage | On a timeout, retrieve issuer status using the original reference. Never approve locally or queue payment for automatic replay. Keep history available when online and offer a support route. |

FC12   Dashboard. Show remaining budgets, pending charges and station activity by vehicle, with the last update time. Notify authorised managers of declined transactions or unusual activity. Mark delayed feeds and reconcile late events before closing a case.

### Acceptance is separate from verification

The issuer may approve a transaction before pump or tank records arrive. Keep payment status separate from physical verification. Reconcile late evidence under section 34. If the driver, station and issuer disagree, use section 42. A cash restriction alone cannot rule out collusion.

## 37. Fleet pilot, pricing and release decision

Proposed trial. After the diesel pilot review, recruit one Lagos employer with 20 vehicles for four weeks. Retain existing cards and stations. Compare with the prior month’s manual process. This reporting trial cannot issue cards, move funds or approve a credit line.

| Owner | Work and evidence |
| --- | --- |
| Week 1   Finance | Agree the test dataset, matching rules and baseline time per 100 transactions. Map one existing card statement and a second source to vehicles and departments. Redact sensitive card data before import. |
| Week 2   Drivers | Capture receipts and odometer readings in the PWA. Test partial refills, changed drivers and unreadable photographs. Record time spent and missing evidence. |
| Week 3   Operations | Reconcile a statement. Test duplicate imports, cash purchases, reversals and a disputed charge. Replay the section 34 example with simulated readings and again with no sensor evidence. |
| Week 4   Product | Compare the finance export with the source statement. Review every exception and measure reconciliation time. Show the customer the report and request a paid renewal at a disclosed price. |

### Proposed acceptance criteria

Accuracy. Account for every statement line as matched or explicitly unresolved. Reconcile posted monetary totals to the kobo. Require zero duplicate charges, cross-company data leaks or automated accusations. A missing sensor reading must never be reported as a zero-litre refill.

Value. Target at least 90% correct automatic matches across all eligible purchases and 30% less staff time per 100 transactions, including corrections. Agree eligibility before testing. Report counts and errors. Continue only with a paying customer and positive contribution.

### Monthly subscription hypotheses

Test ₦1,000 per active vehicle for logbooks, ₦2,500 for reconciliation and exception reporting, and ₦5,000 for enterprise integrations. Quote hardware and connectivity separately. For 20 vehicles at ₦2,500, monthly revenue is ₦50,000 before support and processing costs.

Track potential card fees, agreed revenue sharing, hardware services and partner referrals separately. Count only earned fees. Customer balances, voucher values and fuel spend are excluded from revenue. A successful reporting trial does not clear later payment stages.

Sections 38–43 compare existing services and add tests against the customer’s current tools. Complete the existing-card tests in sections 44–45 before paid rollout.

[FillUp fuel cards](<https://fillup.ng/>)

## 38. Where LitravaEnergies can compete

Sell the first service to fleet finance teams. Let companies keep their current cards and filling stations. Give them one month-end report that explains every charge, identifies missing evidence and shows which refunds actually arrived. Test that offer before funding a card rollout.

### Retail cards and station networks

| Provider | Published offer or constraint | LitravaEnergies response |
| --- | --- | --- |
| TotalEnergies TemC+ [1] | Offers mileage controls, spending limits, eTags and consolidated invoices. Connected features vary by station. | Show what each branch can verify today. Accept an approved statement even when live pump data is unavailable. |
| 11PLC Mobil Card [2] | Participating Mobil and Nipco stations accept the card. The FAQ routes disputes to Verve and describes an in-person form for lost-card balance transfers. | Keep one case record through the issuer handoff. Show the required documents, status and accountable party. |
| NNPC Retail NR Fuel App [3, 4] | Buy in the app and collect at a specified station. One December 2025 reviewer reported conflicting payment results and no fuel. Other reviews were positive. | Give driver and station the same transaction reference. Track payment, dispensing and refund separately. Rehearse this failure before live use. |
| AgileFlex PetrolKaart [5] | Lists tracking and reporting with its card. Published monthly tiers are 5% for 1–10 vehicles, 4% for 11–49 and 3% for 50 or more. | Publish a worked monthly bill. Confirm the percentage base and fees in writing before claiming a price advantage. |

### How to read the evidence

Reviewed 13 December 2026. The ten offerings in this review serve different parts of the petrol market. Public pages describe what providers advertise. One customer report suggests a failure to test and gives no estimate of its frequency. No live accounts, purchases, interviews or local coverage tests were used.

The proposed improvements are hypotheses. A feature missing from a public page may still be available. Reconfirm current terms and branch acceptance before a buying decision.

[[1] TotalEnergies Nigeria](<https://services.totalenergies.ng/totalenergies-cards/our-cards/totalenergies-mobility-card-plus-temc>)        [[2] 11PLC card FAQ](<https://11plc.com/mobil-card/>)        [[3] NR Fuel App](<https://apps.apple.com/ng/app/nr-fuel-app/id6449194237>)

[[4] NR customer reviews](<https://apps.apple.com/ng/app/nr-fuel-app/id6449194237?platform=iphone&see-all=reviews>)        [[5] AgileFlex plans](<https://www.fuelingagilenigeria.com/solutions/fuel-cards>)

## 39. Fleet software, vouchers and petrol discovery

Competitive baseline. Companies can already buy voucher controls, receipt checks and fuel reporting. A credible pilot must measure what LitravaEnergies adds to the software an employer already has.

| Provider | Published capabilities | Design implication for LitravaEnergies |
| --- | --- | --- |
| PetroApp Nigeria [6] | Uses pump and odometer photos, text recognition, attendant checks and location matching. | Photos and location can agree while the receiving tank remains unknown. Track independent vehicle evidence separately. |
| Energy Smart [7, 8] | Markets a broad-use card and a restricted partner card. Its terms identify third-party payment dependencies and possible interruptions. | Let a fleet choose where to spend and separately specify the proof it needs. Keep prior reports accessible during an outage. |
| FillUp [9] | Offers branded cards, single-use vouchers, terminal validation at partner stations and reports by vehicle and station. | Handle partial dispensing, expired vouchers and delayed credits. Show the driver what remains reserved and why. |
| Remis Africa [10] | Offers department budgets, fuel reports, vouchers, expense cards and requisitions. | Compare one consolidated report against the employer’s existing reporting tools. Count manual corrections and staff time. |
| FuelTracker [11] | Publishes free community fuel prices and optional queue reports. Its site cautions that reports may be wrong. | Label source and time. Use reports for discovery. Require station confirmation for a firm price or stock commitment. |
| Go N’ Fill [12] | Advertises metered petrol delivery in Lagos, fleet records and a monthly corporate invoice. | Include authorised delivery invoices in fleet reporting. Test whether this saves time without operating a delivery service. |

### What to build first

Start with imports, mileage and exception handling. Build station confirmation and dispute workflows with willing retailers next. Introduce LitravaEnergies-branded cards only after partner approval, reliable reconciliation and demonstrated customer demand.

Energy Smart’s stated availability and partner coverage are vendor claims. Confirm the exact stations, products and terminal functions required on each route.

[[6] PetroApp verification](<https://petroapp.com/nigeria/our-solutions/verified-fuel-transactions/>)        [[7] Energy Smart cards](<https://energysmartng.com/get-energy-smart-fuel-card.html>)        [[8] Service terms](<https://energysmartng.com/terms-of-service.html>)

[[9] FillUp](<https://fillup.ng/>)        [[10] Remis Africa](<https://apps.apple.com/ng/app/remis-africa/id6443777963>)        [[11] FuelTracker](<https://fueltracker.ng/about>)        [[12] Go N’ Fill](<https://www.gonfill.com/services>)

## 40. One fleet report across providers

Bring Your Own Fuel Card. Match an existing card statement to a second authorised source such as a station invoice or transfer ledger. The company keeps its issuer and payment terms. Sections 44–45 define setup and exceptions.

### Reconciliation rules

PF01   Preview imports. Show the source, period, column mapping, detected currency, row count, amount totals and missing fields. Save a mapping per provider and file version. Stop on an unexpected format change. Require confirmation before posting a batch.

PF02   Separate evidence from spend. Assign each purchase a unique reference and link its receipt, card charge, supplier invoice, expense claim and any refund. Keep each document visible. An invoice can cover many purchases and one purchase can have multiple payment records.

PF03   Protect against double counting. Match by organisation, provider, account and transaction ID first. A shared price, time or vehicle alone cannot merge records. Send ambiguous matches to a reviewer. Reversing an import must leave a visible correction and preserve other sources.

### Rehearsal with fictional figures

| Incoming evidence | Accounting treatment | Net posted spend |
| --- | --- | --- |
| Card A posts ₦60,000 | Create purchase TX01. | ₦60,000 |
| Station invoice references TX01 | Link as supporting evidence. Do not charge again. | ₦60,000 |
| Transfer to station B for ₦36,000 | Create a separate purchase TX02. | ₦96,000 |
| Driver claims ₦60,000 for TX01 | Hold the duplicate claim for review. Do not pay it automatically. | ₦96,000 |
| Issuer posts ₦12,000 refund against TX01 | Apply the credit once. A repeated file leaves the total unchanged. | ₦84,000 |

### Ask LitravaEnergies

Manager   “Why do payments and claims total ₦156,000 when our net spend is ₦84,000?”

LitravaEnergies   “The ₦60,000 claim appears to repeat a card purchase. It is awaiting review. A ₦12,000 refund also posted. That leaves ₦84,000 in net payments. View the linked records to check both adjustments.”

The finance workflow places the hold under company policy. Chat explains the result. Only an authorised reviewer can approve or reject the claim.

## 41. Will this station work for my driver?

Station trial. A station name or national network size cannot answer whether one driver can use a particular card for petrol today. Give drivers a branch-specific answer and an alternative before they leave their route.

### What each station must confirm

| Requirement | Acceptance test |
| --- | --- |
| PF04   Coverage | Record branch, operating hours, fuel grade, card or voucher type, supported terminal functions and date of last successful check. Distinguish company approval from station acceptance. |
| PF05   Price and stock | Show station-confirmed, recent customer report or unknown beside each fact. Record time and source. Expire a quote at its stated deadline. A recent price alone cannot establish stock. |
| PF06   Station access | A verified station manager can update price, stock and temporary outages for its own branch. Record author and time. Repeated conflicting reports trigger a review. Hide other stations’ private terms. |
| PF07   Alternatives | Check contract restrictions and vehicle limits before ranking. If a required field is unknown, offer to request confirmation. If no branch qualifies, offer support. Do not reroute or invite a station without approval. |

### Worked comparison for a 40 L petrol purchase

Assume two eligible stations, equal fees and a fleet-approved marginal driving cost of ₦150 per additional kilometre. The driver’s original route is the baseline. All figures are fictional.

| Station | Pump price | Fuel bill | Extra drive | Trip cost |
| --- | --- | --- | --- | --- |
| A | ₦1,200/L | ₦48,000 | 8 km · ₦1,200 | ₦49,200 |
| B | ₦1,220/L | ₦48,800 | 1 km · ₦150 | ₦48,950 |

Ask LitravaEnergies. “B costs ₦800 more at the pump, but the shorter detour saves an estimated ₦1,050. The trip should cost ₦250 less overall. Both stations currently accept your card.”

PF08   Explain the estimate. Show the actual fuel bill separately from estimated detour cost. Without a route or cost assumption, compare pump prices only. Never treat an estimated saving as cash recovered. If B goes offline, withdraw the recommendation and recheck A.

Suggested freshness rule. For the trial, let a station confirmation expire after 30 minutes or at its own earlier deadline. Remove an unavailable station immediately. Test a 9:00 am confirmation at 9:31 am. It must show “Recheck required” even if a community report is newer.

## 42. When payment and fuel delivery disagree

Scenario. A driver sees a ₦60,000 debit, the station sees a duplicate reference and the driver reports leaving without fuel. Create one case shared by the authorised parties. Show each party the same reference, with private account information restricted to its owner.

### Separate four questions

| Record | Evidence to obtain | Example status |
| --- | --- | --- |
| Payment | Bank or processor confirmation of authorisation, posting or reversal. | ₦60,000 posted. Station acknowledgement pending. |
| Dispensing | Station sale record and linked dispenser event, if available. | Station disputes completion. No pump record yet. |
| Vehicle receipt | Independent vehicle evidence if supported and authorised. | No reliable tank data. Receipt remains unverified. |
| Resolution | Case owner, next update, supporting documents and posted credit. | Open. No money recovered until the credit posts. |

### Operating rules

PF09   Resolve conflicting screens. Check the original reference with the issuer when connected. Otherwise mark the status unconfirmed. Preserve both reports. Never instruct the driver to pay again while the outcome is uncertain. Allow an authorised manager to arrange a separate purchase under company policy.

PF10   Support both sides. Let the station submit its receipt, meter reference or correction. The driver can explain a missing receipt. Finance shares redacted evidence through an approved channel. Show the owner, issuer reference when available and next update in Ask LitravaEnergies.

PF11   Track credits. If the provider agrees to refund ₦60,000 and only ₦40,000 posts, show ₦40,000 credited and ₦20,000 pending. Keep the case open. If the original entry was only a hold, release the reservation without recording a second credit.

PF12   Keep fraud review separate. A conflicting transaction can be a technical failure. When driver and attendant records agree but independent vehicle readings conflict, follow the fuel verification process. Preserve missing evidence as unknown. Require human review and allow appeal.

Release test. Replay a timeout, a duplicate callback, a delayed station response and two partial credits. Expect one purchase, one case, no duplicate payment and a zero balance after the full refund. Do not promise a refund date the issuer has not confirmed.

## 43. What must improve before expansion?

Commercial test. Run the four-week trial in section 37 with one Lagos employer and 20 vehicles. Compare Bring Your Own Fuel Card with existing card reports and manual work. Test access and privacy using section 45.

### Run the same work twice

Finance selects an authorised, redacted sample from two payment sources. Agree what counts as a match before the trial. Compare equivalent batches in both workflows, alternate their order and count all correction time. Keep simulated errors separate from live results.

| Decision | How to measure | Proposed threshold |
| --- | --- | --- |
| Reporting value | Staff minutes per 100 transactions, including imports, reconciliation, corrections and exports. | At least 30% faster than the existing process. |
| Accuracy | Reviewer-confirmed automatic matches divided by all eligible purchases. Account separately for excluded records. | At least 90% correct automatic matches. Every posted naira reconciled. |
| Reliable controls | Replay mixed sources, duplicate claims, missing evidence, disrupted payments and partial refunds using test data. | Zero duplicate postings, false refund closures or automatic accusations. |
| Willingness to pay | Ask finance to renew at a disclosed price. Deduct review, support and provider costs. | One paying employer with positive contribution. No dependence on card income. |

### Pricing test for 20 vehicles

At a proposed ₦2,500 per active vehicle, the monthly fee is ₦50,000. At an illustrative staff cost of ₦5,000 per hour, the software needs to save 10 hours a month to cover that fee through time alone. Exclude unverified fraud savings. Reprice or stop if buyers see insufficient value.

### Station expansion is a separate decision

Check two regular customer routes per city in Lagos, Abuja and Port Harcourt. Check two independent branches per route at different times. Record price accuracy, failed acceptance, support response and evidence availability. Publish only verified capabilities. Recheck after changes. No branch partnership or live payment access is assumed.

Proposed route threshold. Before listing a route as supported, require a confirmed primary and backup station, a tested support contact and a successful rehearsal of a payment dispute. Open each city independently. A national card claim cannot satisfy this test.

Rollout order. Keep diesel first. Validate fleet reporting next. Test petrol stations and vouchers only after approval, then consider bank-issued cards and compatible vehicle integrations.

## 44. Bring Your Own Fuel Card

Required for Fleet reporting after the diesel pilot. A business can subscribe using its existing fuel cards. It retains its issuer, negotiated rates, payment terms and station relationships. No LitravaEnergies card, new station contract or fuel purchase through LitravaEnergies is required.

### Set up an existing card

BC01   Register. In Fleet, select Fuel cards and then Add existing card. An authorised manager chooses the organisation, provider and card label. Use a masked reference or issuer alias. Never request a PIN, full card number, login password or one-time code.

BC02   Assign. Record the vehicle, driver or shared pool, department and effective dates. For a pool card, confirm the vehicle for each purchase. Route overlaps and unassigned purchases to finance. Do not infer a vehicle from the current cardholder.

BC03   Import. Start with an authorised, redacted CSV or Excel statement. Preview the period, field mapping, totals, duplicate rows and rejected records using section 40. If the format is unsupported, supply a template and preserve the last successful report.

### What the user sees for each card

| Access level | Available functions | Limit visible to users |
| --- | --- | --- |
| Statement import | Match posted transactions to receipts, mileage and vehicle assignments. Export exceptions. | Show the statement end date and upload time. No live balance, freeze or spending control. |
| Connected reporting, later | With issuer permission, retrieve supported records. Display the last successful update and any missing periods. | Read-only access cannot authorise transactions or enforce budgets. Show a warning if the feed stops. |
| Issuer controls, later | Enable only specific actions supported by an approved issuer agreement. Require the right role and separate confirmation. | Show a request as pending until the issuer confirms it. Never imply that all cards from a provider support the same actions. |

BC04   Protect original terms. A company budget on an imported card triggers a reporting alert only. A change inside LitravaEnergies cannot amend issuer terms or release credit. Do not charge a per-litre fee for imported activity. Count a vehicle once per billing period even if it uses several cards.

Compatibility is verified by statement format and account permissions. The providers in section 38 are research examples. No direct connection or partnership is assumed.

## 45. Existing-card workflow and release tests

Example for a Lagos sales fleet. A company uses one card for several vehicles and sometimes pays an independent station by transfer. Finance wants a monthly report without changing suppliers. Drivers confirm odometer readings and attach receipts in the PWA.

### Ask LitravaEnergies

Fleet manager   “How much petrol did our sales team buy last month? Which purchases still need a receipt?”

LitravaEnergies   “The records show 850 L purchased so far, including 700 L by card and 150 L by transfer. The card statement covers 1–30 November, but transfers stop on the 26th. Two purchases need receipts. Would you like to add the missing four days?”

The report labels the period incomplete and links to the two entries. A later upload refreshes totals without duplicating existing rows. The consumption calculation still requires the evidence in section 33.

### Acceptance tests for the first Fleet release

| Scenario | Required result |
| --- | --- |
| BC05   Multiple cards | Import two different providers’ records with the same last four digits. Keep the cards separate. Match by organisation, provider, account reference and transaction ID. Require review if the identity remains ambiguous. |
| BC06   Reassignment | A card is reassigned on 15 November. A 14 November purchase posts on 16 November. Attribute it to the vehicle using the card on the 14th. For a shared card without vehicle evidence, leave the purchase unassigned. |
| BC07   Lost card | On an import-only card, show the issuer’s verified reporting route or direct the user to the issuer’s official channel. Record the loss and alert the fleet manager. Never claim that it has been blocked. |
| BC08   Disputed charge | Without a connection, prepare a redacted case summary for finance. Show “Awaiting issuer submission” until finance records the handoff. Track the issuer reference and check subsequent statements for the actual credit. |
| BC09   Remove access | Revoke a staff member’s access and retest chat, exports and saved links. Disconnecting a provider stops future sync. Retain permitted historical records under the agreed retention rules. Never cancel the underlying card. |

BC10   Release decision. The finance lead signs off the source totals and exceptions. Product checks section 43 targets and the clearance record in section 47. Block rollout for any cross-company disclosure, duplicate charge or unsupported claim that funds moved or a card was frozen.

## 46. Nigerian licensing review

Decision for the pilot. Continue development and demonstrations with fictional data. All live services are pending review. These controls apply to every release, including free trials, private invitations and features described as available at launch elsewhere in this PRD.

### What needs a decision

The Nigerian Midstream and Downstream Petroleum Regulatory Authority (NMDPRA) regulates several distinct activities. Owning no fuel or vehicles limits our role. It does not establish an exemption for software, referrals or supplier services.

| Activity | Regulatory basis | Decision needed before launch |
| --- | --- | --- |
| Services to suppliers | Regulation 10 requires a permit for companies providing services in the sector. Licence and permit holders must engage appropriately permitted providers. | Plan for a Midstream and Downstream Oil and Gas Industry Service Permit (MDOGISP). Ask which category covers each service and whether any falls outside scope. |
| Supplier discovery and orders | Section 174(2)(c) of the Petroleum Industry Act and regulation 9(1)(b) cover distribution, marketing and retail trading. | Ask whether recommending sellers, inviting quotes or recording buyer acceptance constitutes regulated marketing or trading. Assess households and businesses separately. |
| Matching fees | The proposed fee depends on accepted litres. The fee structure alone cannot settle how the platform should be classified. | Compare a flat software subscription with the proposed ₦10/L supplier fee. Obtain a decision on each before charging it. |
| Exchange or clearing | Regulation 132 requires a trading licence for operating a petroleum liquids commodities exchange and separate authority to act as its clearing house. | Describe private quotes and buyer selection. Confirm their classification. Do not operate an exchange, clear trades or settle fuel payments. |

### Who does what

Independent suppliers quote, sell, invoice and arrange delivery. Buyers pay suppliers directly. Service fees appear on separate platform invoices. Supplier permits cannot stand in for a review of LitravaEnergies. An approved platform service cannot qualify a supplier either.

Reviewed 13 December 2026. The legal references identify the issues for Nigerian counsel and NMDPRA. The launch controls in sections 47–48 are internal policy. No official determination is recorded here.

Primary sources     [Petroleum Industry Act 2021, s. 174](<https://pia.gov.ng/wp-content/uploads/2022/08/PIA-2021_compressed-1.pdf#page=128>)

Midstream and Downstream Petroleum Operations Regulations 2025     [Regs. 9–10](<https://faolex.fao.org/docs/pdf/nig241187.pdf#page=15>)       [Reg. 132](<https://faolex.fao.org/docs/pdf/nig241187.pdf#page=56>)

## 47. Controls for live services and fees

RG01   Start disabled. Keep demonstrations separate from production. Use fictional companies, balances, messages and orders. Block external invitations, live recommendations, real invoices, payment requests and supplier bookings in the demo environment.

RG02   Record the decision. The founder records the company, activity, product, customer type, territory, fee basis, authority, evidence link, decision date, conditions and expiry or next review. Nigerian counsel reviews the written response and records its scope. Attach any required permit and verify its validity before release.

RG03   Authorise narrowly. Product enables only the reviewed scope after founder and counsel sign-off. Record whether a permit was obtained or the activity was confirmed outside scope. Pending, denied, expired, suspended or missing decisions keep the affected action off. Silence and application receipts do not count as clearance.

### Release tests for engineering and operations

| Test case | Required behaviour |
| --- | --- |
| RG04   Reporting only | If only reporting is cleared, let authorised users reconcile historical invoices. Block live introductions, supplier ranking, invitations, quotes and awards. Check paid subscriptions separately. |
| RG05   Fee pending | With matching and ordering cleared but no fee approval, record a new 600 L order at a ₦0 matching fee. Never accrue a hidden fee. Later approval cannot change the original order. |
| RG06   Bypass attempt | Repeat a blocked action through the PWA, chat, API, staff console and scheduled tasks. Reject it on the server, explain the restriction and log the attempt. Do not replay it after approval. |
| RG07   Expiry during a booking | Recheck before invitation, bid, award, supplier dispatch update and billing. On expiry or suspension, stop affected actions, alert both parties and escalate open obligations. Preserve permitted records, support and complaints. Never cancel a contract automatically. |
| RG08   Expansion | A decision for one Lagos location cannot automatically open the rest of Lagos State, another territory, petrol, Jet A-1, cards or finance. Check documented scope and the additional requirements in sections 12, 19–20 and 31–36. |
| RG09   Restore access | Test a renewed permit with a narrower scope. Require fresh review and approval. Restore only covered actions and retain the previous decision, actor, timestamp and reason in the audit history. |

Release evidence. Engineering saves test results with the decision record. Operations tracks expiry dates and pauses affected features if permission changes. Review any change to fees, contracts or payment flows before enabling it.

## 48. Request for written regulatory guidance

Draft for founder and counsel review. Send the final request to NMDPRA before the live pilot. Record the reference, response and follow-up questions under RG02. No enquiry has been submitted as part of this draft.

### Proposed enquiry

Subject — Classification of LitravaEnergies procurement software and supplier matching in Nigeria

Dear NMDPRA team,

We are developing LitravaEnergies, a platform for businesses and households to compare independent fuel suppliers and manage purchase records. We propose to begin with prepaid diesel orders in eligible service zones across Lagos State.

A buyer may invite an existing supplier or ask the software to suggest eligible suppliers. Each supplier sets its own price and sends a private quote. The buyer selects an offer and contracts directly with the supplier. The supplier invoices the buyer and arranges delivery. The buyer pays the supplier directly.

We would not own, store, resell, transport or dispense fuel. We would have no fleet or delivery drivers. We would neither hold customer funds nor clear trades. We propose separate platform invoices for software subscriptions and, if permitted, a fee to suppliers of ₦10 per accepted litre on qualifying marketplace orders.

Please advise in writing on the following questions.

1. Which services require an MDOGISP under regulation 10? Which category, documents and application route apply to record keeping, supplier introductions and order management?

2. Would supplier recommendations, private competitive quotations or recording a buyer’s acceptance require marketing, trading or other authorisation? Does the answer differ for an existing supplier, a new match, a household or a business?

3. Would either proposed fee change the classification? Could subscriptions for reporting operate independently while matching or per-litre charges remain disabled?

4. Would this quotation process fall within regulation 132? Please identify any further approvals, operating conditions or appropriate referral before we begin live service.

Thank you for your guidance.

LitravaEnergies founding team

### Before sending

Include the registered company name and contact details, a buyer-to-supplier transaction diagram, sample quotes, separate invoices, draft terms and screenshots using fictional data.

Service permit enquiries    mdogisp@nmdpra.gov.ng      [Official contact](<https://mdogisp.nmdpra.gov.ng/Home/Contact/Contact>)       [Permit portal](<https://mdogisp.nmdpra.gov.ng/>)
