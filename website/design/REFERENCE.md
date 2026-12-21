# LitravaEnergies  /  Creative direction

17 December 2026 · Founder review

## Website references

| Reference | Observation | Choice for LitravaEnergies |
| --- | --- | --- |
| [Fuel Me](https://www.fuel.me/) | Its homepage explains procurement by bringing vendors, deliveries, pricing and invoices together. It separates its role from the fuel company’s. | Name the independent seller up front. Show a household or hotel buyer the delivered total, including the supplier’s delivery charge. Retain the buyer’s choice. |
| [Linear](https://linear.app/) | Visitors encounter a concrete project with tasks, a project brief and an example question on the homepage. | Let a reviewer make one decision in each chapter. Changing the deadline can eliminate every quote, and a newly found ticket changes the invoice dispute. |
| [Stripe](https://stripe.com/) | Its homepage groups several financial workflows under a common product identity. | Keep one visible brand and one navigation strip. Distinguish the products by availability, decision and imagery. |

These are references for positioning and interaction. Their site copy, customer logos, metrics, layouts and photography are excluded from the build. The founder selected the refined Double L on 14 December 2026. Use the root brand assets for its two nested strokes and outlined wordmark. The name and symbol have yet to undergo formal clearance.

## The journey

A point of lime light traces the road beside an independent supplier’s unbranded tanker. It curves past an independent LPG terminal, follows a customer vehicle down an expressway and turns around the jet intake. The five-second Higgsfield Seedance 2.5 tanker clip follows native scroll in both directions. The poster remains visible during loading, on video failure and with reduced motion. These illustrative Nigerian settings use no identifiable landmarks. No scene implies ownership or service availability.

| Scene | Scroll distance | Visitor decision | Status |
| --- | --- | --- | --- |
| Diesel terminal at blue hour | 0.82 viewport heights | Which offer fits, did the full amount arrive and when should we reorder? | Lagos State pilot preview |
| LPG vessels | 1.06 | Compare offers, weights and equivalent electricity output | Planned services and available calculator |
| Traffic | 1.08 | Can we verify a refill, compare stations and track cost per kilometre? | Planned PMS fleet services |
| Jet intake | 0.78 | Can the operator trace costs from private quotes to tickets, invoices and applied credits? | Jet A-1 research |

The opening is quiet, the lane follows the car and the jet intake closes the sequence. A gallery, cut list or split layout would separate the journey. A static poster or editorial article would lose the motion cue. A live dashboard could suggest operational data. A timed film would give the reader less control over pauses.

## Changing the sequence

- Segment weights in index.html set duration. Preserve the order of the scene, caption and chapter arrays. The fallback spacer uses the sum of the weights.
- The local runtime controls image scale and blends neighbouring frames across 0.23 viewport heights. The route reads the seam width directly from the markup. The route follows three pairs of Bézier curves and an elliptical arc in 1923 × 818 image space. When recropping, keep CSS object positions and the mapping in story.js aligned.
- On phones, keep the cab and trailer below the editorial copy at a maximum image height of 98vw, move the car along the visible lane and trace the rim of the intake. On small landscape screens, keep the availability label. Avoid hiding the action under browser chrome.
- Reduced motion switches directly to the current scene. It removes the moving route, camera push, pointer effect, text drift and smooth jumps. Scrolling works in both directions without capturing wheel events.
- The proposed voice is plain Nigerian English. Use litres, naira and WAT. Give the evidence behind a choice. A card charge or missing ticket raises a question, never a finding of fraud.

## Current opening

Lead with “Cut fuel costs. Stay in control.” Use Estimate savings and Explore Enterprise alongside diesel quote access. Retain the six menus, cinematic chapters and Coming Soon labels. Follow docs/WEBSITE_AND_PROFILE.md and docs/SAVINGS.md. Keep the estimator local and ephemeral. Run node tools/verify_savings.cjs and node tools/test_savings.mjs.
