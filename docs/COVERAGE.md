# Location and supplier coverage

## Launch decisions

| Phase | Addressable market | Conditions |
| --- | --- | --- |
| 1 | Lagos State, Nigeria | Validate household and business service separately for each delivery location. |
| 2 | Abuja and Port Harcourt | Assess each city independently before expansion. |
| 3 | Other commercially viable Nigerian cities | Require evidence of demand, eligible capacity and operational viability before adding a market. |

A launch market describes who may express interest. Each proposed service still needs evidence for the exact territory, supplier, activity, product and customer type under PRD §§46–48. A supplier based in Lagos may cover only a small part of it. LitravaEnergies owns no fuel and operates no vehicles. Suppliers sell, invoice, arrange transport and control dispatch. Buyers pay suppliers directly. No live recommendations, bookings, messages, payments or fees are enabled.

## Product requirements · ZN01–04

Store state, LGA, neighbourhood and delivery site separately from commercial service zones. Candidate areas include Lekki, Victoria Island, Ikoyi, Lagos Island, Ajah, Ibeju-Lekki, Epe, Ikeja, Maryland, Yaba, Surulere, Apapa, Amuwo-Odofin, Festac, Oshodi, Isolo, Alimosho, Ikorodu, Agege, Ogba and Badagry. These are examples for discovery. They are neither an official boundary dataset nor a list of enabled areas.

1. Let households and businesses enter an address or select an authorised site. Confirm uncertain locations and keep precise coordinates private. Changing site invalidates the current shortlist and quote review.
2. Store versioned zone polygons or geodesic radii with an origin, distance in metres, effective dates and product. Use PostGIS. Define boundary inclusion explicitly. Return a seller once when areas overlap. Require review if equally applicable delivery fees conflict.
3. Match on site, product, active zone, current supplier credentials, contract, payment conditions, time, quantity and available capacity. Never infer ETA from straight-line distance. Recheck on invitation, quote and award.
4. Show the full delivered cost for each eligible offer, expiry and an explanation. Keep excluded offers separate. If none fit, distinguish lack of coverage, volume limits and missed deadlines. Offer a change of site or time without substituting it automatically.
5. Let operations review reasons for unmet demand by zone without exposing personal addresses. Record who created, changed, suspended or reopened a zone. Suspension blocks new activity and preserves permitted historical review.

See ZN01–04 in [the PRD](../PRD.md) and [fictional cases](../fixtures/coverage.json). The prototype uses sample site labels and fee schedules. Actual geocoding, boundary validation, availability and dispatch are outside the preview. A diesel decision grants no airport or Jet A-1 access.

## Try the simulation

Use [the local setup](LOCAL.md) to start PostgreSQL. For an existing Windows workspace, set `$env:DB_PORT='55433'` in every API shell. From apps/api with the venv active, run `python -m alembic upgrade head` then `python -m app.seed`. Restart the API and rebuild the web app. The [local application](http://127.0.0.1:3000/) reads areas from the database. Select **Check coverage** for each site. Switch between the resulting site buttons. Site names and pins are held in tab memory and disappear on reload. Use test data only.

| Example with 600 L prepaid within three hours | Expected demonstration |
| --- | --- |
| Lekki | Tide House Demo at ₦766,000 and the usual Palm Quay Demo at ₦771,000. Switch to usual only. |
| Yaba | Arch Road Demo at ₦755,000 and Palm Yard Demo at ₦756,500. |
| Lagos Island | Arch Road Demo also serves this area in the fixture, with a different delivery fee. |
| Epe | Mapped but no qualifying sample supplier. No invented estimate. |
| An unlisted name | No inferred location. Keep the site label and enter a fictional point where available. |
| Longitude 3.365, latitude 6.505 | Yaba and Surulere overlap. Both sellers have conflicting fees at 600 L. No prices appear until clarified. |
| Credit required | No qualifying prepaid example. No switch of payment terms. |

The independent website adds Ikeja, Yaba, Epe and Badagry to its fictional Lekki hotel exercise. In that independent scenario Epe is paused. In the database example Epe is mapped with no eligible offers. The application uses its own illustrative coverage data. No public provider or geocoder is called.

## Configuration and calculations

[fixtures/lagos.json](../fixtures/lagos.json) contains deliberately simplified synthetic geography, local names and fictional prices. No geometry or administrative assignment should be used as an authoritative map. Starter areas include Lekki, Victoria Island, Ikoyi, Lagos Island, Ajah, Ibeju-Lekki, Epe, Ikeja, Maryland, Yaba, Surulere, Apapa, Amuwo-Odofin, Festac, Oshodi, Isolo, Alimosho, Agege, Ogba, Ikorodu, Badagry. This is an open list. Add a market row and a zone with an LGA, neighbourhood, polygon and sample point, then attach each supplier rule separately. PostgreSQL stores WGS84 polygons, including non-rectangular shapes. The fixture importer uses rectangular envelopes. Multiple zones can overlap. Several rows may represent different parts of a neighbourhood.

- Migration 0002_coverage extends service_zones without deleting the original Lekki Phase 1 record or touching its two sites. The legacy zone has no market mapping and cannot supply a default match. Both market and zone must permit preview. The separate active flag remains false. A suspended named area cannot borrow a nearby example. A point can use any independently enabled zone containing it in the selected market.
- Migration 0003_demo_terms links a fictional sample site to an incumbent and optional exclusivity. This is an illustration of a specific example, never permission to see a real supplier’s terms. A manually entered point carries no assumed relationship. Future authenticated requests must resolve the actual site, relationship, product, access and agreement on the server. A new pin cannot override a contract.
- The public comparison reads only synthetic coverage columns and the migration revision. It does not read tenant sites. The spatial index supports ST_Covers including the perimeter. ST_DWithin on geography also enforces each delivery radius in metres from the supplier origin. Distance is straight-line and never used to manufacture a travel time.
- Both the supplier and its lane must be verified in the fixture. Require operational eligibility, discovery consent, applicable terms, minimum litres, available capacity, payment compatibility, price, delivery cost and supplier-specified timing. Missing evidence fails closed. Compare only eligible examples in integer kobo. Example totals contain the unit price times litres plus one all-inclusive delivery fee. Where several qualifying rules cover a supplier, show it once at the earliest eligible time if charges agree. Withhold that supplier’s comparison when fees conflict, flag the need for clarification and continue to show unaffected sellers. Break ties by on-time and in-full performance only when all tied suppliers have ten resolved examples or more, then timing and stable ID. Real private bids retain the full rules in [Workflows](WORKFLOWS.md).
- Seeding adds missing rows without overwriting local edits. For a supplier configuration rehearsal, copy its desired rules to a JSON list using the fields in [the example](../fixtures/supplier-rules.json). From apps/api run `python -m app.coverage_config tide ../../fixtures/supplier-rules.json` only when deliberately staging changes to that fictional supplier. New or edited lanes return to unverified status even if the file claims approval. The whole edit rolls back on invalid references. The command uses the local owner role. It is a configuration tool, not a customer account or verification workflow. Existing users cannot edit coverage over HTTP. The [private M1 workspace](M1.md) stores assigned delivery sites and versioned supplier area snapshots independently.

## Controls required before expansion

Operations must manage zone revisions and activation with named reviewers, timestamps, effective dates, evidence and audit records. Suspension removes the affected lane from new comparisons and requires revalidation before any later transaction. Supplier users may propose their own zones, origin, limits, coverage radius and charges. Independent reviewers verify scope and operating capacity. Owners cannot self-approve. Show added, changed, paused and unverified rules separately.

Monitor per-zone eligible supplier counts, capacity, unmet demand and gaps by reason, time window and customer type. Deduplicate requests crossing zone boundaries. Separate unmapped pins, disabled service, absent suppliers, eligibility, price, access, volume and payment conflicts. Restrict staff access and aggregate small cohorts to protect sites. The [M8 desk](M8.md) records deduplicated fictional shortlist failures and suppresses small groups. Verified real boundaries, routing, live inventory and real identity verification remain outside the simulation.

## Private M3 matching

The [M3 workspace](M3.md) uses separate simulated zone switches, discovery profiles and revision-specific service windows. An owner-defined PostGIS view tests a saved pin against independent service boundaries and radii. It projects lane identifiers and straight-line distances without giving the API role private coordinates. A suspended home zone blocks all fallback. Within an enabled market, equivalent fees collapse and conflicting valid fees withhold the supplier for clarification. The server rechecks eligibility on invitation, bid, comparison and preview. The public examples remain independent of private requests.

## Project 1.7 · Scope and controls

Track research geography independently from eligible supply sites. Abuja, Kaduna and Kano remain outside active coverage. No inherited access from a route, pipeline, neighbouring site or a gas report. Record provider, scope, start, evidence date and expiry.
