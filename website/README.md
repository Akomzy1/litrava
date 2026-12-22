# LitravaEnergies website

**v1.9.2** · Choose any of the six service groups in the desktop header or the mobile drawer. Upcoming rows have no target. Interactive previews open fictional examples and Gas offers a working calculator. The four chapter controls and Explore Gas remain independent.

**Open index.html in a browser.** You can double-click it after extracting the entire folder. All images, fonts, scripts and example data are local. No installation or credentials are needed.

Run `python tools/preview_site.py` from the repository root. See [build and test commands](../README.md#run-the-website). The steps below describe the source files.

## Edit in VS Code

1. Choose **File → Open Folder** and select the extracted **website** directory. If you already use the LitravaEnergies starter, you can place this directory inside its root. Keep the starter’s existing files intact.
2. Edit a chapter in index.html and refresh the browser. For an optional local server with Python 3, choose **Terminal → Run Task → LitravaEnergies: Preview website** and visit [the local site](http://127.0.0.1:4500). Stop the task with Ctrl+C in its terminal.
3. Use the four chapter buttons or scroll forward and back. Open **Explore Diesel** to check quotes, deliveries and generator costs. Use **Explore Gas** to test the buyer, supplier and plant views, draft an interest note or examine an LPG invoice. Select **Compare energy costs** to edit the figures. Open **Explore Fleet** to review mileage, a card charge and station detours. Choose **Explore Aviation** for Jet A-1. Compare fictional offers and review the sample invoice. The top menu also has a supplier guide and sample support questions.
4. After editing, run `python3 tools/portable.py` from this directory, or `py -3 tools/portable.py` on Windows. This rebuilds LitravaEnergies_Preview.html for sharing. The source files remain separate.

## Find the right file

| File | Edit here |
| --- | --- |
| index.html | Page content, icons, image order and timing weights |
| style.css | Type, colour, responsive cropping, accessibility and dialogs |
| story.js | Scroll position, camera alignment, chapter controls and lime route |
| gas.js | Buyer modes, supplier eligibility, private quotation and five-plant stock examples |
| energy.js | Local generator calculator, validation and disposable interest note |
| services.js | Shared service groups, availability, local targets and disclosure behaviour |
| demo.js | Fictional offers, report examples, user guidance and FAQ text |
| brand/ | Generated copies of the approved Double L logo, icon and tokens. Edit the root brand folder. |
| design/REFERENCE.md | Website research, design choices and motion map |
| qa/ | Review checklist and test history |
| vendor/ | Bundled motion runtime and MIT licence |
| assets/ | Local diesel.webp, gas.webp, fleet.webp and aviation.webp scenes, the tanker film in two sizes, fonts and licence notices |

## Suggested first Codex prompt

> Read AGENTS.md and design/REFERENCE.md. In the website folder, run the local preview and walk through all four chapters. Show me the mobile and desktop results. Preserve the one-stage journey, editable vector branding, reduced-motion option and local-only samples. Keep the planned services clearly labelled. Follow qa/CHECKS.md and rebuild the portable preview when making changes.

## Scope

This is a marketing prototype for private review. The separate application with M7 reliability controls simulates procurement and support. On this website no accounts, lead collection, live AI, orders, credit, payments or supplier connections are active. Values are illustrative. No image documents real operations. Before public release, review claims, name and symbol availability, technical accessibility, asset rights and applicable business approvals.

The diesel preview addresses households and businesses across Lagos State. The Lekki hotel illustrates a single fictional comparison. No named location, sample or video proves service availability. Check the location FAQ and the no-script introduction in both exports.

## Project 1.9

Open Gas → Compare energy costs → Try the fleet and power examples. Try the generator, fleet and missing data options. Also check the LPG comparison and Enterprise → Review an invoice. The fictional examples never send data.

From the project root run `python website/tools/portable.py` and then `node tools/verify_gas_site.cjs`. The test uses Node built-ins. For an existing marketing application, follow [the selective upgrade instructions](../GAS_BUYER_SUPPLIER_PROMPT.md).

## Rehearse the four chapters

From the repository root run `python website/tools/portable.py`, `node tools/verify_service_menus.cjs`, `node tools/verify_gas_site.cjs`, then `python tools/preview_site.py`. In a second terminal run `node tools/test_service_menus.mjs`, `node tools/test_gas_site.mjs` and `node tools/test_preview.mjs`. Chrome runs locally with the installed Playwright dependency. Restart the preview after changing source files because it serves a fixed public snapshot.

## v2.0 · cost control

Lead with “Cut fuel costs. Stay in control.” Use Estimate savings and Explore Enterprise alongside diesel quote access. Retain the six menus, cinematic chapters and Coming Soon labels. Follow ../docs/WEBSITE_AND_PROFILE.md and ../docs/SAVINGS.md. Keep the estimator local and ephemeral. Run node tools/verify_savings.cjs and node tools/test_savings.mjs.

Edit estimate.js and demo.js. Rebuild the portable page with python website/tools/portable.py. Keep internal plan assumptions out of public files.

### Pricing and access · v2.1

PRD v0.23 and LEPA01–12 govern pricing. Show Free at ₦0, Business and Enterprise with Request pricing, and Enterprise Plus with Custom pricing. Keep interview figures internal. Confirmed premium terms end immediately at the exclusive UTC end. Recheck protected reads, writes, AI, jobs and reconnects. Preserve fuel agreements, ordinary orders, history, disputes and free supplier access. No live trials, payments or messages.

Run `node tools/test_pricing.mjs` from the root for pricing, all ten comparison rows, focus, the savings calculator and private price exclusion.
