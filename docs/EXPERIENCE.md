# Interaction and design

Design for one-handed mobile use at 360 px and efficient desktop review. Follow [the brand guide](../BRAND.md) for the Double L, deep navy and vivid lime palette, readable naira amounts, strong focus indicators, clear text labels and 44 px primary targets. Pair severity with words and icons. Test zoom, keyboard navigation, screen reader names and contrast. Prefer plain Nigerian English, litres, WAT and unambiguous dates. No decorative dashboard numbers or claims of guaranteed quality.

## Buyer onboarding

Show both choices at the outset. Buyers can privately invite suppliers they trust or discover new suppliers through LitravaEnergies. Explain that comparing alternatives requires the buyer’s permission, compatible terms and eligible suppliers serving the delivery site. Keep a private invitation private.

## Location entry

Use Lagos State as the initial market. Offer a searchable list plus an unlisted location path, a clearly labelled sample point and keyboard-accessible site switching. Explain why a site has no result. A service outage, an unrecognised location, a suspended zone and no eligible supplier need distinct next steps. Never replace a missing quote with estimates. The local preview uses ephemeral fictional sites. The M1 workspace checks assigned sites on every private request.

## Navigation and screens

| View | Main job | Essential states |
| --- | --- | --- |
| Welcome, sign-in and site picker | Enter simulation, verify identity, choose permitted context | No access, expired challenge, revoked membership, sign out |
| Buyer home and /requests/new | Reorder into a fresh draft or ask for a shortlist | Empty state, site eligibility, permissions, offline draft, budget and frequency clarification |
| /suppliers and /agreements | Invite, connect, review versions and exclusivity | Private vs discoverable, declined, expired, records only, amendment pending |
| /requests/{id} | Check delivered total, time and excluded offers, review and approve | Quote expiry, no offers, fee disclosure, stale review, checking result |
| /bookings/{id} | Follow supplier milestones and record accepted litres | Delayed, assigned recipient, missing proof, shortfall, quality issue |
| Supplier workbench and job view | Bid privately and manage own assignments | Expiring quotes, expired permit, stock change. Driver sees assigned delivery only |
| Finance workspace | Match payments and statements, view ageing and exceptions | Pending, disputed, partial credit, duplicate, export denied |
| Ask and Help | Ask a question or open a case in context | Sources, no data, retry, form fallback, review summary, human handoff |
| Operations | Resolve exceptions and review eligibility | Time ordered queue, reason, owner, next update, evidence and history |

Use a persistent Simulation label on every screen, document and notification. Clearly identify the seller. A persistent primary action on mobile must never obscure terms. Desktop tables turn into labelled mobile rows. Show delivery total before unit price. Confirmation repeats seller, quantity, deadline, fee, total and payment arrangement. Review is separate from submission. Say “Supplier reports departure” and “Payment reported, awaiting supplier confirmation” accurately.

## PWA acceptance

Serve over HTTPS when hosted, loopback for development. Supply manifest, stable ID, standalone display, scope, start URL, names LitravaEnergies, 192 and 512 px icons, install guidance after first value, no mandatory install. Cache only versioned static assets and a generic offline shell. Never cache authenticated HTML or API results, URLs with secrets, proof, requests or conversations.

With device permission persist only litres and preferred time. Clear on logout, context switch and session invalidation. If safe association cannot be established, discard. Label Offline · Draft only. Reconnect refreshes session, site, terms, availability, prices and time before explicit submission. Never background-send queued mutations or chats. Refresh stale versions between actions. Use generic opt-in alerts with secure deep links, in-app history and simulated SMS/email fallback for critical changes. Test permission denial.

## Project 1.7 · Scope and controls

Show recipient, sites, expiry and decline on reciprocal invitations. Distinguish external history from purchase actions. Put unresolved amount, owner, missing evidence and next step first. For Abuja label all assumptions, comparable units, excluded costs and individual site uncertainty. No map or supplier list may reveal unconfirmed coverage.

## Public service menus

Desktop buttons and mobile disclosures share six groups. A badge identifies each upcoming item. Only working examples and the energy calculator can receive focus inside a group. Enter or Space toggles the current group. Up and Down cycle through its actions, and Left and Right move across desktop groups. Tab follows document order. Escape returns to the group control. A second Escape dismisses the mobile drawer. Allow scroll within tall lists and keep the drawer close button visible. Retain direct chapter shortcuts and local Ask Litrava and Get Started routes.

## Gas navigation and participation

The desktop Gas button opens its service list and brings the Gas chapter into view. Arrow Down focuses the calculator. Escape restores focus. On phones, expand Gas in the menu or choose chapter 02 to try Explore Gas. The three status rows are text. Use labelled active controls only inside the separate fictional walkthroughs. A role-specific local note clears on change, discard or exit. No personal fields, tracking, lead submission or persistent storage.

Lead with “Cut fuel costs. Stay in control.” Use Estimate savings and Explore Enterprise alongside diesel quote access. Retain the six menus, cinematic chapters and Coming Soon labels. Follow docs/WEBSITE_AND_PROFILE.md and docs/SAVINGS.md. Keep the estimator local and ephemeral. Run node tools/verify_savings.cjs and node tools/test_savings.mjs.
