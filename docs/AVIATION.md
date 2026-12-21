# LitravaEnergies Aviation

**Aviation fuel. Intelligently managed.** Help operators follow a Jet A-1 purchase from agreed terms through to an applied credit. Start with the finance team of one charter operator at one Lagos airport. Future audiences include airlines, private and corporate flight departments, helicopter operators and their eligible suppliers.

All three workstreams are deferred from the diesel application. The website illustrates them using fictional data. Airport, product, organisation, activity and expiry checks remain separate from Lagos State diesel coverage. The supplier retains control of fuel, quality release, transport and aircraft servicing. No airside operations, dispatch, payment custody or lending by LitravaEnergies.

## A1 · Reconciliation and reporting

**First test** — Compare 20 invoice cases in an isolated workspace. Start with contract versions, delivery tickets, invoices and adjustments. Use fictional records in the kit. For any later study using redacted records, first obtain permission and agree on retention and deletion.

1. Match files by operator, airport, service date, supplier, product, unit, aircraft or trip and ticket. Keep the original field and page reference. Let reviewers resolve uncertainty.
2. Separate fuel from handling, permits, fees, taxes and FX. Flag differences and duplicates as questions. Report rejected flags alongside detected errors.
3. Record the supplier response, evidence, owner and due date. Confirm each adjustment with a human reviewer. Keep questioned amounts, credit notes, credits applied and cash refunds separate.
4. Test optional flight and route reports, renewal alerts and accounting exports after the initial review. Preserve unsupported allocations. An uplift measures purchased fuel, not fuel burned in flight.
5. Measure the thresholds in PRD §26. Only consider a monthly reporting subscription if the operator accepts a price above measured cost. Test free supplier replies. Do not assume revenue or count a flagged amount as money saved.

**Example** — A 10,000 L bill against 9,800 L of tickets at ₦1,500/L leaves ₦300,000 under review. A valid extra 100 L ticket reduces that to ₦150,000. If a supplier issues that credit and applies ₦90,000, ₦60,000 remains outstanding.

## A2 · Private procurement after separate review

An operator asks for 8,000 L at a specified airport, service time and payment term. Resolve the exact date and time zone. Use only active airport-specific permissions and suppliers allowed by the agreement. If the contract is exclusive, keep that supplier and suppress alternatives.

- Show supplier-confirmed availability with its timestamp and expiry. Missing or expired evidence means unknown. A draft enquiry never confirms an order.
- Let the assistant explain eligible suppliers with sources. Require review before an invitation and fresh approval before award. Keep bids private. Recheck budget, offer version, eligibility and supplier confirmation at the point of action.
- Compare the full amount due, units, payment date and service charges. Require sourced FX and unit conversions. Hold comparisons when data is missing. Never silently change the selected supplier.
- Follow one private transaction through reconciliation before considering another airport. Leave all real transactions disabled in the kit.

| Illustrative 10,000 L offer | A | B |
| --- | ---: | ---: |
| Fuel | ₦15,000,000 | ₦15,100,000 |
| Service charge | ₦180,000 | ₦30,000 |
| Upfront total | ₦15,180,000 | ₦15,130,000 |
| Total if B adds ₦80,000 for deferred terms | ₦15,180,000 | ₦15,210,000 |

B has the lower upfront cost by ₦50,000. With the extra fee, A costs ₦30,000 less. The payment dates differ. Show both options and let the buyer decide. This example assumes zero taxes and does not offer financing.

## A3 · Multi-airport accounts and partner finance

Keep separate statements per creditor, airport and currency. Scope reporting to current access and remove restricted sites from exports. Track commitments against budget by aircraft and department. Keep results accessible when financing is declined.

Consider buyer credit and supplier invoice financing only through approved partners. Show lender, fees, due dates, settlement terms and default responsibility. Prevent duplicate financing against the same invoice and count exposure across the authorised facility. No automatic credit approval.

## Commercial tests and implementation

Start with the subscription experiment in §26. Later options include premium reporting, multi-airport accounts, enterprise integrations and separately reviewed procurement or partner fees. Treat these as hypotheses.

Use [requirements](../requirements.csv), [example data](../fixtures/expansion.json) and [build prompts](../BUILD_PROMPTS.md). Follow AV01–25, PRD §§19–26 and §§46–47. Do not add Jet A-1 to diesel ordering. A new portal label or favourable research finding cannot activate a commercial service.

## Project 1.7 · Scope and controls

Keep private statement and evidence rules by operator, flight and airport. Independent aviation decisions still apply. No approval or timing is inherited from Abuja gas research.
