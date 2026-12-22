# Website review · v1.9.2

With the rebuilt preview running, run `node tools/verify_service_menus.cjs` and `node tools/test_service_menus.mjs` at the project root. Follow the [service menu brief](../../SERVICE_MENUS_PROMPT.md). Compare the six sections with the [service matrix](../../docs/SERVICES.md#service-navigation-in-v192). Confirm keyboard and touch access, mutually exclusive lists, focus return and the sticky close control in landscape.

- Fleet → Investigate a Card Charge. Select the 12 L reading and check the ₦60,000 explanation.
- Aviation → Reconcile a Jet A-1 Invoice. Include the extra ticket and confirm the 100 L gap.
- Gas → Compare Energy Costs. A tariff of ₦1,125/SCM gives equal monthly operating costs.
- For suppliers → Preview a Buyer Invitation. Confirm the two-party explanation and try the two directions without sending a message.

## Website review · v1.9.1

See [the upgrade report](../../docs/UPGRADE_1_9_1.md) for the 17 December results, exceptions and captures. Repeat with the local preview on port 4500 and Chrome installed. Run `node tools/verify_gas_site.cjs`, `node tools/test_gas_site.mjs` and `node tools/test_preview.mjs` from the repository root.

1. Scroll Diesel → Gas → Fleet → Aviation and back. With reduced motion enabled, use each chapter button. Check the heading, active section and visible focus.
2. Open Gas by pointer and keyboard. On narrow screens expand Gas inside the main menu. Verify three informational rows, one calculator, outside dismissal, Escape and return focus.
3. Compare default assumptions, then enter 1,125 and 1,200 as tariffs, clear output, try a negative value and reset. Verify monthly and annual direction and units.
4. Use Explore Gas to try a private quote, then Hybrid with permission. Vary evidence, exclusivity and confirmation. Test supplier eligibility and opt-in separately. Inspect five branches, the Ikeja forecast, missing evidence and the one-use invoice credit.
5. In each role prepare a note. Copy manually or via the clipboard button, then change area, discard or close. Confirm no draft remains and no submission occurs. Open Compare Energy Costs from Ask Litrava.

## Earlier review notes · 13 December 2026

The following checks refer to the earlier interactive prototype in WebKitGTK with simulated viewport sizes. The updated brand export has separate checks in the root STATUS.md. Repeat visual testing when changing the layout. No physical iPhone, Android device or Chromium build has been certified. The reduced-motion review forces the media preference in a temporary copy. This is a prototype review, not a formal accessibility audit.

## Repeatable checks

1. Load index.html and the portable preview offline. Scroll slowly to the car and aircraft, then back to diesel. Check the current chapter, readable copy and the return button. Use the buttons in the lower navigation to jump in both directions.
2. Compare 600 L by 3 pm. B costs ₦766,000, A costs ₦771,000, C misses the deadline. Set noon and confirm no suitable offer. Reset, select 1,500 L, then check A wins at ₦1,900,500.
3. Check the fleet sample. 450 km divided by 50 L gives 9 km/L. Clear the full-tank confirmation and verify that the consumption estimate disappears.
4. Open the aviation sample. The first difference is 200 L. Include the extra ticket and check the amount changes to 100 L and ₦150,000.
5. Try the guided question about finding a supplier, the supplier guide and FAQ disclosures. No submissions should occur.
6. Review small portrait and landscape layouts, tablet and desktop. Check the page and open dialog for horizontal overflow. Set reduced motion and confirm the zoom and moving point disappear.

## Before release

Test keyboard and screen reader navigation, 200% browser zoom and physical phone browsers. Test browser chrome resizing and slower devices. Recheck colour contrast against any replacement imagery. Review public claims, terms, rights and approvals. Keep all sample wording visible until actual services have been authorised.

## Verified locally

Passed scripted checks for chapter state, sample controls, header and footer clearance, page width and quote panel width in the portable file at 1280 × 800, 320 × 568, 360 × 640, 390 × 844, 568 × 320, 820 × 1180, 844 × 390, 1240 × 760 reduced motion. The reduced-motion variant reported a hidden path and no zoom. The source scripts also passed Node syntax checks.


## 14 December 2026 · Packaged SITE review

The earlier SITE review used Chrome via Playwright Core. Run the [project commands](../../README.md#run-the-website), then repeat the checks above. The local review scripts ran from the enclosing workspace using `node qa/test.cjs` and `node qa/video.cjs`. The static build and its Python tests use the standard library alone.

- [Desktop](desktop.jpg) and [mobile](mobile.jpg) show seven scroll positions plus the sample comparison. The lagoon opening felt calm, the car brought motion and the intake filled the final frame. A shorter dissolve kept the route legible between scenes. The landscape scrim was strengthened and the portrait bridge was moved below the controls.
- Viewports checked at 1440 × 900, 1366 × 768, 1280 × 720, 1024 × 768, 844 × 390, 768 × 1024, 720 × 450, 568 × 320, 390 × 844, 360 × 640 and 320 × 568. Active captions, header clearance, footer clearance and width checks passed. The mobile and desktop clips measured 960 × 408 and 1600 × 680. Shorter downloads and chunked writes resolved connection resets during local testing.
- Chapter buttons, previous and next, reverse scrolling, playback and pause, return from aviation, keyboard focus, Escape dismissal, supplier information, FAQs, scripted questions, reduced motion and static fallback passed. The offline file passed all three demos at 1366, 390 and 320 px. A separate motion pass confirmed the offline video advanced and reversed.
- The 600 L comparison showed B at ₦766,000 and A at ₦771,000. C was late. Noon excluded every offer. After reset, 1,500 L selected A at ₦1,900,500. Fleet reporting showed 9 km/L until the full-tank confirmation was cleared. Adding the ticket reduced the invoice gap from 200 L to 100 L and ₦150,000.
- Final browser pass recorded zero page errors and zero failed requests. Physical iOS and Android browsers, a screen reader, native 200% zoom and a formal accessibility audit remain open.

For the Lagos State revision, verify that the first chapter and no-script introduction identify Lagos State. The location FAQ must explain local eligibility, later cities and the pre-launch restriction. Keep the fictional Lekki hotel comparison intact.

## Project v1.3 · Additional checks

In Compare quotes, switch among the five synthetic delivery sites at 600 L by 3 pm. Expect B for Lekki, A for Ikeja, B for Yaba, paused for Epe and no eligible supplier for Badagry. Reset to the original hotel. Choose Aviation → Explore aviation → Compare sample offers. B starts ₦50,000 lower. The extra ₦80,000 changes the result to A by ₦30,000. Return to the services list and open the invoice example. The third ticket leaves ₦150,000 under review. The follow-up distinguishes ₦90,000 applied from ₦60,000 outstanding.

The supplied kit reports that scripted WebKitGTK checks exercised these paths in the portable file at 1280 × 800, 390 × 844, 320 × 568 and 568 × 320. Device and cross-browser testing remain open.

## Project v1.4 · Diesel and fleet menus

- Explore Diesel → Check a delivery. Switch between 570 L and 600 L. Expect a 30 L shortfall and a quantity match respectively.
- Estimate generator costs. At 120 L/day expect 12 L/hour, ₦390/kWh and a refill review in three days. Select 160 L/day to see two days. Remove reliable data to suppress estimates.
- Explore Fleet → Investigate a card charge. Compare absent, unchanged and increased readings. Missing evidence never becomes a confirmed loss.
- Compare two stations. Including the detour makes B an estimated ₦250 cheaper. Excluding it makes A ₦800 cheaper at the pump. Withdrawing stock confirmation removes B from the comparison.
- Open the fleet report. Expect 9 km/L and ₦133.33/km. Uncheck the evidence to suppress consumption. Recheck the five-site quote demo and both aviation examples.

## 14 December 2026 · Integrated v1.4.1

Rebuild the portable preview, start the site and run `node tools/test_preview.mjs` from the project root with npm dependencies and Chrome installed. Set PLAYWRIGHT_CHANNEL to use another installed Playwright channel. The screenshots for this release went to .local/qa141. The [desktop](desktop.jpg) and [mobile](mobile.jpg) sheets show the updated journey.

Chrome passed the eleven viewport checks listed above. The five locations, reset, quantity and deadline cases, delivery and generator examples, three fleet exercises and two aviation exercises passed offline at 1366, 390 and 320 px. Checked reversible video, playback, chapter controls, keyboard focus, dialog dismissal, reduced motion and the no-script fallback. No page errors or failed requests were recorded. The earlier device and accessibility limitations still apply.

## Project v1.4.2 · Scene checks

Open the Diesel chapter and confirm that both the cab and tank are visible at the start on a narrow phone. Check the road trace beneath the tanker, contrast behind the quote controls and the proposed Lagos State pilot label. Switch to Fleets, then Aviation, then back to Diesel. Verify the expressway has no local landmarks. Confirm that reduced motion removes the trace and zoom while leaving all three chapters accessible.

Run the current checks in tools/test_preview.mjs against a freshly rebuilt site. The review sheets above track the latest version. Bridge references describe previous releases.

## 15 December 2026 · Integrated v1.4.2 results

The [desktop](desktop.jpg) and [mobile](mobile.jpg) sheets show the updated Diesel → Fleets → Aviation journey. The latest run of `node tools/test_preview.mjs` wrote individual captures under .local/qa142. The 11 desktop, tablet, phone and landscape layouts passed in Chrome. The new crop check measured the visible width of the cab and tank in portrait. A separate test blocked the mobile MP4 and confirmed the poster decoded and sample quotes remained usable.

The 1600 px desktop film advanced with scroll. The 960 px offline film advanced and reversed on mobile. The reduced-motion preview loaded no video element and kept direct chapter controls, sample dialogs and keyboard focus. All three product exercises passed offline at 1366, 390 and 320 px. No unexpected browser errors or failed requests were reported. Physical phone and screen-reader checks remain open.

## Private and gas examples

Test both invitation directions, disputed and corrected invoices, matched and unknown LPG weights, matched generation and mileage comparisons and unavailable output. Check the panel at narrow and desktop widths. Preserve focus, private scope, fictional labels and no live gas CTA.

## 16 December 2026 · Project 1.7 preview

Ran node tools/test_preview.mjs against the loopback preview and the standalone file with networking disabled for the offline tests. Chrome passed 11 viewport checks from 320 × 568 to 1440 × 900, including landscape, direct and reverse navigation, reduced motion and the missing-film fallback. The diesel, fleet and aviation examples passed offline at widths 1366, 390 and 320.

The additional checks exercised both invitation directions, invoice dispute, payment and credit states, LPG quantity differences, missing weights and generator, fleet and missing-meter comparisons. The dialogs fit the viewport and returned keyboard focus. Reviewed local screenshots in .local/qa142 including energy-320.jpg, energy-1366.jpg, 390-0.jpg and reduced.jpg. Chrome emulation only. Physical devices, screen readers and other engines were not tested in this pass.

## Enterprise v2.1 · 21 December 2026

Chrome local simulation passed the savings suite at seven sizes, the six service menus at nine sizes, the Gas suite at seven and the cinematic preview at eleven plus three offline checks. Include keyboard, reverse scroll, reduced motion, narrow layout, invalid money, negative results, reset, clear and local-only input checks. Review [phone](../../docs/website-review/v20-390-home.png), [desktop](../../docs/website-review/v20-1440-home.png), [phone estimate](../../docs/website-review/v20-390-estimate.png) and [desktop estimate](../../docs/website-review/v20-1440-estimate.png). These are browser viewports. Device acceptance is separate.

### Pricing and access · v2.1

PRD v0.23 and LEPA01–12 govern pricing. Show Free at ₦0, Business and Enterprise with Request pricing, and Enterprise Plus with Custom pricing. Keep interview figures internal. Confirmed premium terms end immediately at the exclusive UTC end. Recheck protected reads, writes, AI, jobs and reconnects. Preserve fuel agreements, ordinary orders, history, disputes and free supplier access. No live trials, payments or messages.

Run `node tools/test_pricing.mjs` from the root for pricing, all ten comparison rows, focus, the savings calculator and private price exclusion.
