# Petrol · Fleet management and fuel verification

**Explore Fleet** is for employers that run vehicles. Keep existing fuel-card issuers and station contracts. The customer controls vehicles, drivers and routes. Participating independent stations dispense petrol. No residential petrol delivery or LitravaEnergies fleet is proposed.

## What to build first

**F1 · Bring Your Own Fuel Card.** Accept supported redacted CSV or spreadsheet statements, receipt images and odometer entries. Use masked card aliases only. Show extraction confidence and let an authorised user correct readings. Keep a digital fuel log by vehicle, driver, assignment time, branch, product, payment method and employer. Match a receipt to its existing purchase. Prevent double-counting cash, transfers, card transactions, claims, refunds and reversals. Preserve manual entry when image extraction fails.

Generate a monthly report covering kilometres, litres purchased, supported consumption estimates, spending, cost per kilometre, budget variance, missing evidence and open cases. A 450 km full-to-full interval with complete 20 L and 30 L purchases at ₦1,200/L yields 9 km/L, 11.1 L/100 km and ₦133.33/km of purchase cost. When evidence is incomplete, show confirmed purchases separately. Keep card controls and payments disabled.

## Investigating a possible cash exchange

A driver and attendant could record a sale without dispensing petrol. Check the statement, station receipt, assigned vehicle, time, location where permitted, odometer, tank capacity, compatible pump record, level change and prior pattern. State which facts each source supports.

| Fictional 50 L card purchase | Display | Next step |
| --- | --- | --- |
| Card, receipt and GPS agree but no validated tank reading | Insufficient evidence | Seek independent evidence without making an accusation |
| Reliable 12 L before and 12 L after, valid time window, no other movements | 50 L unexplained, ₦60,000 under review | Check timing, vehicle, device calibration, pump record and explanations from both parties |
| Reliable 12 L before and 62 L after on a compatible tank | Evidence supports a 50 L increase | Retain evidence, reconcile the charge and investigate separate conflicts if present |

Use device-specific tolerances. Missing evidence cannot by itself prove wrongdoing. Provide private responses, correction, second review for adverse findings and appeal. Separate a disputed amount, confirmed loss and recovered money. Never automatically deduct salary, freeze a card or sanction a driver.

## Later services and operating limits

- **F2 · Stations.** Check branch approval, freshness, stock, card compatibility, time and price. Show the pump bill and estimated detour separately. For 40 L, A at ₦1,200/L with 8 extra km costs ₦49,200 including travel at ₦150/km. B at ₦1,220/L with 1 extra km costs ₦48,950. B is an estimated ₦250 cheaper overall. With no supported route cost, compare bills only. Withdraw B if stock is stale.
- **F2 · Payment partners.** Review digital vouchers, bank-issued physical or virtual LitravaEnergies cards and issuer-confirmed limits individually. Specify vehicle, time, spend ceiling, product, branch, reversal and dispute behaviour. Never collect PINs or full card details. Separate later partner credit from prepaid access.
- **F3 · Operations.** Evaluate permissioned GPS and telematics, route optimisation, fuel forecasts, station alerts, mileage-based service reminders and supported driver efficiency comparisons. Avoid ranking drivers with incomplete records or incomparable duties. Explain each result and allow correction.
- **F3 · Finance.** Track corporate allowances, departmental budgets, business-trip fuel reimbursements and accounting exports. A settled card payment blocks duplicate reimbursement. Internal spending limits never imply bank authorisation. Require a stable reference and reconcile retries before any integration is approved.
- **Ask LitravaEnergies.** Explain which vehicles have missing receipts, prepare a report or draft a case. Use approved data only. No automated fines, new cards, real-time controls or unreviewed actions.

F1 is the proposed petrol study after the LPG decision. The planned trial uses 20 vehicles and four weeks in Lagos. Follow PRD §§31–45 for pricing hypotheses, evidence and acceptance thresholds. Treat issuer and integration support as unconfirmed until tested.

## Project 1.7 · Scope and controls

Compare CNG and petrol only on matched operating periods, duty and routes. Include secondary fuel and flag incomplete readings. Separate commercial availability from a research scenario. See [Abuja](ABUJA.md).
