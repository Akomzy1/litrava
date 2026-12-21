# Fictional examples

Use hotel.json as an expected-result test vector, not an API response to hardcode. Map aliases to seeded IDs in M0–M4. Start the simulated clock at now. Quote times are UTC with a Lagos local deadline of 15:00. The three companies have valid fictional credentials, service range 100–2000 L, prepaid terms and opted-in profiles. Buyer is hotel-1 with non-exclusive incumbent A. Seed a second organisation and an exclusive site limited to A as negative controls. Never send a message to a real company.

ledger.json is an unrelated private historical account, not a credit product. expansion.json is for later offline tests. Amounts ending in _kobo are integers. Never load expected answers as authoritative totals, permissions or settlement records. Policy combinations in policy.json are test inputs only. All external effects remain disabled.

The hotel remains a Lekki Phase 1 example. lagos.json supplies a separate fictional location catalogue with 21 starter areas, four demo suppliers and several service rules per supplier. Coordinates, administrative labels and shapes are illustrative. supplier-rules.json is an example of staging edits for review. See [coverage](../docs/COVERAGE.md).

Use coverage.json for fictional site-level offers, constraints and expected outcomes. Amounts are integer kobo and arrival times are hours in WAT. The Jet A-1 offer example in expansion.json illustrates how fees can change the lower total. No sample establishes market rates, an enabled delivery zone, airport eligibility or an offer of finance.

Use operations.json for the generator, station comparison and petrol card evidence examples. The generator interval assumes one generator, no stock movements and a corroborating meter. The sensor example assumes reliable evidence unless a reading is missing. These simplified examples are not production scoring rules.

## Enterprise and gas examples

The fictional enterprise batch holds total, duplicates, invalid, suppressed, connected and eligible counts. Statement values are opening, billed, allocated, credited, disputed, outstanding and uncontested in kobo. Events store ID, applied amount and remaining balance. Fee rows hold origin, mode, bid, award and billing gates, settled litres, disputed litres and expected kobo. Gas quotes use original quantity, unit, kobo per quoted unit and freight. Branch inputs use stock, daily rate, reserve, lead days, depletion days and review day. Abuja uses one illustrative common metering basis. All raw values are fictional. Internal checks do not grant any publishing rights.
