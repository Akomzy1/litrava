# LitravaEnergies v1.9.2 • All service menus

Extract the ZIP into a separate folder. Keep the working application open in VS Code and add the extracted LitravaEnergies folder as a reference using **File → Add Folder to Workspace**. Paste this single block into Codex.

```text
Implement the v1.9.2 LitravaEnergies service menus in my existing marketing website. Use the separate extracted folder containing SERVICE_MENUS_PROMPT.md as a read-only reference. Inspect the working tree and project instructions first. Preserve M0–M5 and later work, existing local edits, app routes, authentication, migrations, backend behaviour, data and milestone records. Do not overwrite the checkout, reset Git, deploy, commit or push.

Use website/services.js in the reference kit for the shared service catalogue and behaviour. Review website/index.html, style.css, demo.js, gas.js and story.js. Adapt the changes to my existing framework and design system. Keep one homepage, the Double L, navy and lime palette, existing chapter imagery, accessibility, reversible native scrolling and reduced-motion behaviour. Never embed the portable HTML into the app.

Add matching desktop dropdowns and expandable mobile sections for Diesel, Gas, Fleet, Aviation, Enterprise and For suppliers. Keep Ask Litrava and Get started available. Preserve the four chapter shortcuts. Use one catalogue for both layouts. Show a readable “Coming Soon” badge on each unimplemented service. Render those rows as informational text without a link, click handler, focus target or live action. Place working fictional demonstrations under “Interactive previews”. Only use “Calculator” for the working Gas comparison. Do not claim commercial availability. If a preview is missing locally, port the matching fictional example from the reference or mark it Coming Soon until it works. Do not downgrade any genuinely working local features.

Use the following catalogue.

Diesel
Coming Soon — Find a Diesel Supplier, Place a Diesel Order, Track a Delivery, Request a Quality Check.
Interactive previews — Compare Diesel Quotes, Check a Delivery, Estimate Generator Costs.

Gas
Coming Soon — Find a Gas Supplier, Become a Gas Supplier, Manage My Gas Business.
Calculator — Compare Energy Costs. Keep it functional and preserve the separate Explore Gas examples.

Fleet
Coming Soon — Manage My Fleet, Connect Existing Fuel Cards, Monitor Fuel Use Live, LitravaEnergies Fuel Cards.
Interactive previews — Review Fleet Mileage, Investigate a Card Charge, Compare Petrol Stations.

Aviation
Coming Soon — Find a Jet A-1 Supplier, Request Private Quotes, Track Flight Costs, Manage Multiple Airports.
Interactive previews — Reconcile a Jet A-1 Invoice, Compare Jet A-1 Offers.

Enterprise
Coming Soon — Audit & Financial Controls, Fuel Consumption Monitoring, Fraud Detection, AI & Business Intelligence, Integrations, Book a Demo.
Interactive previews — Enterprise Overview, Procurement Management, Invoice Reconciliation, Estimate Your Savings.

For suppliers
Coming Soon — Become a Supplier, Invite My Buyers, Submit Private Quotes, Track Receivables.
Interactive previews — Supplier Guide, Preview a Buyer Invitation. Keep the invitation fictional and explain the two-way confirmation of sites and existing agreements.

Open one dropdown at a time. Support click, touch, Enter, Space, arrow navigation, Tab, visible focus, Escape, return focus and outside-click dismissal. Expose expanded state. Keep all rows within the viewport, allow tall menus to scroll, keep mobile dismissal reachable and ensure text and badges wrap cleanly. Preserve the chapter navigation, private account examples, supplier guide, Ask Litrava, FAQs, direct calculator and offline preview.

This task is marketing navigation only. No account creation, real invitations, registration, data collection, trading, credit, payments, dispatch, external calls or deferred application work. Independent suppliers sell and arrange delivery. Keep the Lagos prepaid diesel pilot proposed, Gas and Fleet planned, Aviation and Abuja gas research separate, and Solar out of the navigation.

Update relevant docs, tests and public asset manifests. Run the appropriate build, lint and tests for the current project. For the supplied static structure run python website/tools/portable.py, node tools/verify_service_menus.cjs, node tools/verify_gas_site.cjs, python tools/verify_kit.py and python tools/verify_brand.py. Test desktop, small phones, landscape and tablet. Verify every menu row and destination on both layouts, status parity, dismissal, keyboard controls and the existing samples. Version 2.1 has 25 Coming Soon rows and 15 working links across six service menus, plus separate Pricing navigation.

Complete the edits and report changed files, verified checks, gaps, the local preview URL or command and screenshots where possible. Do not change milestone completion or start another milestone.
```

## Quick review

Open **Fleet → Investigate a Card Charge**. Change the tank reading and review the explanation. **Connect Existing Fuel Cards** must remain an informational row. On mobile, open **Menu → Aviation → Reconcile a Jet A-1 Invoice** and include the third ticket. Return to **Gas → Compare Energy Costs** and check that the calculator still works.

### Pricing and access · v2.1

PRD v0.23 and LEPA01–12 govern pricing. Show Free at ₦0, Business and Enterprise with Request pricing, and Enterprise Plus with Custom pricing. Keep interview figures internal. Confirmed premium terms end immediately at the exclusive UTC end. Recheck protected reads, writes, AI, jobs and reconnects. Preserve fuel agreements, ordinary orders, history, disputes and free supplier access. No live trials, payments or messages.
