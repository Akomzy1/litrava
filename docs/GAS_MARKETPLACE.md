# Gas buyers, suppliers and plant operators

**Product specification • v1.9.1 • PRD §21, GS01–28**

An LPG plant should be able to join with its existing supplier, reconcile a disputed delivery and decide later whether to invite competing offers. A supplier should be able to bring its own buyers, manage receivables and choose which new requests to answer.

The website uses fictional examples. The application stages below are deferred. The proposed first commercial pilot remains prepaid diesel at eligible Lagos State sites. The next commercial study is bulk LPG in Lagos. Abuja natural gas research is separate. The platform has no fuel inventory, fleet, dispatch role or custody of funds. Independent sellers quote, invoice and arrange delivery. Buyers pay them directly.

## 1. Who joins

| Segment | Buyer examples | Independent supplier examples | First useful task |
| --- | --- | --- | --- |
| Bulk LPG | Refilling plants, hotels, restaurants, commercial kitchens, bakeries, factories and schools | Bulk LPG suppliers and depot operators | Compare delivered ₦/kg and reconcile weighbridge records |
| CNG | Transport companies, logistics fleets and industrial users | CNG distributors and station operators | Compare equivalent journeys and metering conditions |
| Industrial natural gas | Manufacturers, estates, hospitals and commercial sites | Natural gas marketers and eligible industrial gas providers | Reconcile tariff, meter basis, invoice and credits |
| Gas-to-power | Independent power producers and large energy users | Independent providers serving suitable sites | Compare cost per metered kWh, reliability and conversion assumptions |
| LNG | Large industrial customers | Eligible LNG providers | Later feasibility research only |

Only the first row is proposed for the initial gas trial. Refilling plants can serve households independently. Direct household refills or deliveries are outside this scope. A provider may have several roles. Each organisation, role, product, activity and site needs an independent decision.

## 2. What visitors can try now

Open **Gas → Explore Gas**. All four choices use local data. No entry creates an account or sends a request.

| Action | Example | Next step |
| --- | --- | --- |
| Find a Gas Supplier | Change sourcing mode, opt in to alternatives and test exclusivity | Prepare a buyer interest note or inspect a supplier invitation |
| Become a Gas Supplier | Change approval state and opt into a fictional opportunity | Prepare a supplier note or inspect a buyer invitation |
| Manage My Gas Business | Move from five-plant overview to a branch, then remove evidence | Review branch records or prepare an operator note |
| Compare Energy Costs | Compare equivalent generator output under two cost structures | Check assumptions, then try existing CNG and power examples |

The first three let visitors create a disposable note with a role, interest and broad location. Changing any choice invalidates the note and acknowledgement. Closing, leaving or discarding clears the draft. The visitor may copy the text manually. No contact fields, file uploads, storage, tracking, transmission or success message. A draft does not authorise a future approach.

## 3. Onboarding and existing relationships

**Buyer.** Verify the organisation, purchasing authority, approvers and delivery sites. Record quantity and unit, order cadence, site constraints, product specification, delivery window, payment preferences and partner restrictions. Store private requirements only with authority. A verified buyer still needs permission for each sourcing action.

**Supplier.** Review identity, signatory, permitted gas activities, products, supply origin, service territory, capacity, site evidence, supporting documents and expiry dates. Use draft, pending review, correction required, approved, suspended, expired and declined states. Log reviewer, evidence version, dates and reason. Renewal requires a fresh review. Keep discovery off by default. Approval alone cannot publish a profile or reveal a lead.

**Invite either way.** A buyer may invite a supplier and a supplier may invite a buyer. Show the minimum invitation identity and scope. Independent acceptance, verified authority and approval of each shared site are required. Prevent duplicate relationships when both invite at once. Expired, declined or revoked invitations confer no access. Exclude customer lists, other buyers, bank details, competing bids, prices and balances. Select historical records separately after confirmation. Disconnect stops future access and respects retained audit rights.

**Preserve their agreement.** Record version, effective dates, pricing basis, freight, tolerance, credit limit, due dates, exclusivity, approving signatories and permitted sites. Keep each party’s internal notes separate. A new version requires both parties. Unsupported or conflicting terms permit records-only review until resolved. Importing a purchase cannot create a quote, order, reminder, credit approval or fee. Existing credit is the supplier’s exposure. LitravaEnergies never finances or guarantees it.

## 4. Sourcing and private negotiation

| Mode | Audience | Rule |
| --- | --- | --- |
| Private Network / My Supplier | Approved existing partners | Default. No search outside the relationship. |
| Marketplace | Eligible opted-in new suppliers | Explicit buyer choice and compatible terms required. |
| Hybrid | Existing and approved new suppliers | Buyer selects the audience. Each seller sees only its own bid history. |

Private records remain usable without opting into discovery. Check restrictions before displaying or sharing any request. Exclusivity, uncertain rights, expired approvals or revoked consent block alternatives. Invalidate consent when recipient set, terms, location, quantity or product changes. Never silently widen a request when no bids qualify.

1. Draft a request for quotation by site. Show audience, scope, validity, approval limits and agreed supplier costs for human review. Separate recurring demand from each fresh request.
2. Eligible suppliers may decline or submit private price, unit, freight, taxes, timing, validity, commercial terms and evidence. Avoid exposing identifying details before both sides are authorised. Keep negotiation revisions immutable. No access to competitors’ quotes.
3. Filter incompatible units, insufficient capacity, expired evidence, unsuitable windows and conflicting terms before ranking comparable offers. Explain exclusions. Show delivered total, ₦/kg, timing, terms and trade-offs. The buyer decides.
4. Recheck permissions and current version at every read, change and approval. A material revision cancels stale approvals. Preserve a clear no-match result. Simulations end without a real award, message, fee or dispatch.
5. In later authorised records workflows, reconcile agreement, approved order or import, supplier ticket, independent receipt, invoice, direct payment, credit note and dispute. Preserve evidence and corrections. Export only the authorised scope.

**Fictional 20 t request.** At matching terms, 20 × ₦990,000 plus ₦300,000 freight is ₦20.1m or ₦1,005/kg. New A at ₦1,000/kg delivered totals ₦20m. New B at ₦1,010/kg totals ₦20.2m. A is ₦100,000 below the incumbent. Remove permission and neither new offer is visible. No automatic award.

## 5. Day-to-day value

### One operator with five plants

| Lagos example | Stock kg | Target kg | Gap kg |
| --- | ---: | ---: | ---: |
| Ikeja | 3,000 | 8,000 | 5,000 |
| Yaba | 2,200 | 7,200 | 5,000 |
| Epe | 4,500 | 8,500 | 4,000 |
| Ikorodu | 1,800 | 4,800 | 3,000 |
| Surulere | 3,200 | 6,200 | 3,000 |
| **Total** | **14,700** | **34,700** | **20,000** |

Targets illustrate planning. Combine only authorised sites of the same business with compatible product, terms, timing, storage limits and delivery routes. Keep allocations by site. Deduct confirmed inbound stock only once and exclude unreliable data. Cross-company pooling requires separate consent and review under the [Abuja plan](ABUJA.md). No group order is created.

At Ikeja, 3,000 kg on hand, 500 kg reserve, 1,000 kg/day and one day of lead time imply a review in 1.5 days. Show underlying readings, freshness and known arrivals. Suppress unsupported forecasts. Reorder reminders and optional AI recommendations may explain assumptions and draft a schedule. A human must approve each new request. A form must remain available without AI.

### Buyer controls and supplier accounts

- Reconcile opening stock, accepted receipts, transfers, sales, returns, adjustments and closing measurements. Match physical movement separately from branch cash and supplier claims.
- For 1,000 kg sold at ₦1,200/kg with supported cost of ₦1,000/kg, gross profit is ₦200/kg or ₦200,000. ₦900,000 collected plus ₦300,000 sold on agreed credit reconciles ₦1.2m sales. Missing cost suppresses margin. Report branch performance separately from consolidated results.
- Track invoices, direct receipts, open and overdue balances, disputed amounts, credit exposure, limits, due dates, reversals and applied credits by agreement. A ₦20m invoice less ₦19.65m confirmed direct payment leaves ₦350,000. If the entire balance is disputed, exclude it from overdue reminders. Applying a valid ₦350,000 credit once clears it.
- Give suppliers an opportunity inbox, private quotation history, customer statements, own sales trends and demand estimates with evidence dates. Restrict forecasts to authorised records. No competitor pricing, identifiable buyer demand maps or automatic collections.

## 6. Commercial tests

All supplier participation and basic buying are free at launch. Never post, accrue or simulate a supplier liability, even for a new introduction, dispute closure, repeat order or historic approval. Preserve freight, tax, private terms and direct supplier settlement. Only buyer organisations can choose Business, Enterprise or contracted Enterprise Plus software. Keep onboarding, training and integrations separate. No live billing, public price, paid ranking or guaranteed savings.

## 7. What to validate before expanding

Run GAS0 interviews with 10 Lagos plant operators, five suppliers and five commercial buyers. Ask for redacted workflows and specific pain points. Record the time to close a delivery, stockout frequency, disputed kg, overdue exposure and willingness to pay. Test whether private accounts alone justify a subscription. Use the decision criteria in [GAS.md](GAS.md). Do not claim any interview, demand, revenue or coverage before evidence exists.

For future lead capture, agree the owner, purpose, minimum contact channel, notice version, lawful basis, permissions, retention, withdrawal, deletion, audit, duplicate handling and incident path before enabling storage. Separate research, onboarding, discovery, marketing and introductions. No consent is inherited. Product launch and each site require separate decisions under PRD §§46–48.

## Buyer software and consent

Gas buyer organisations may later test plant and multi-branch management, procurement, audit and reporting under the buyer plan catalogue. No monetisation through sellers.

A future lead system needs a stated purpose for each role, an identified data controller, a privacy notice, minimised collection, separate affirmative consent for each channel and sharing purpose, scoped access, a retention and deletion schedule and a withdrawal process. Record notice versions and withdrawals and honour suppression before any outreach. These requirements are deferred. The website offers only a volatile, non-personal note, copied on request to the visitor's clipboard. Discarding a note cannot erase an external copy.
