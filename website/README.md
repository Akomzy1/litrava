# LitravaEnergies website

**Open index.html in a browser.** You can double-click it after extracting the entire folder. All images, fonts, scripts and example data are local. No installation or credentials are needed.

Run `python tools/preview_site.py` from the repository root. See [build and test commands](../README.md#run-the-website). The steps below describe the source files.

## Edit in VS Code

1. Choose **File → Open Folder** and select the extracted **website** directory. If you already use the LitravaEnergies starter, you can place this directory inside its root. Keep the starter’s existing files intact.
2. Edit a chapter in index.html and refresh the browser. For an optional local server with Python 3, choose **Terminal → Run Task → LitravaEnergies: Preview website** and visit [the local site](http://127.0.0.1:4500). Stop the task with Ctrl+C in its terminal.
3. Use the three chapter buttons or scroll forward and back. Open **Explore Diesel** to check quotes, deliveries and generator costs. Open **Explore Fleet** to review mileage, a card charge and station detours. Choose **Explore Aviation** for Jet A-1. Compare fictional offers and review the sample invoice. The top menu also has a supplier guide and sample support questions.
4. After editing, run `python3 tools/portable.py` from this directory, or `py -3 tools/portable.py` on Windows. This rebuilds LitravaEnergies_Preview.html for sharing. The source files remain separate.

## Find the right file

| File | Edit here |
| --- | --- |
| index.html | Page content, icons, image order and timing weights |
| style.css | Type, colour, responsive cropping, accessibility and dialogs |
| story.js | Scroll position, camera alignment, chapter controls and lime route |
| demo.js | Fictional offers, report examples, user guidance and FAQ text |
| brand/ | Generated copies of the approved Double L logo, icon and tokens. Edit the root brand folder. |
| design/REFERENCE.md | Website research, design choices and motion map |
| qa/ | Review checklist and test history |
| vendor/ | Bundled motion runtime and MIT licence |
| assets/ | Local diesel.webp, fleet.webp and aviation.webp scenes, the tanker film in two sizes, fonts and licence notices |

## Suggested first Codex prompt

> Read AGENTS.md and design/REFERENCE.md. In the website folder, run the local preview and walk through all three chapters. Show me the mobile and desktop results. Preserve the one-stage journey, editable vector branding, reduced-motion option and local-only samples. Keep the planned services clearly labelled. Follow qa/CHECKS.md and rebuild the portable preview when making changes.

## Scope

This is a marketing prototype for private review. A separate local M0 application demonstrates service health and fictional site comparisons. The later procurement and PWA milestones remain planned. No accounts, lead collection, live AI, orders, credit, payments or supplier connections are active. Values are illustrative. No image documents real operations. Before public release, review claims, name and symbol availability, technical accessibility, asset rights and applicable business approvals.

The diesel preview addresses households and businesses across Lagos State. The Lekki hotel illustrates a single fictional comparison. No named location, sample or video proves service availability. Check the location FAQ and the no-script introduction in both exports.
