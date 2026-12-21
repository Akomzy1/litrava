# LitravaEnergies v1.9.1 • Gas buyers and suppliers

**For an existing VS Code project, including M5 or later**

1. Extract LitravaEnergies_Project_v1_9_1.zip beside your working project. Rename the extracted reference folder **Litrava-reference-1.9.1** so it is easy to distinguish.
2. Keep your current working project open in VS Code. Choose **File → Add Folder to Workspace** and add **Litrava-reference-1.9.1**. Alternatively, give Codex its full path.
3. Paste the single block below in Codex from the working project. For a preview first, open the reference file **website/LitravaEnergies_Preview.html → Gas → Explore Gas**.

## Paste this into Codex

```text
Implement the LitravaEnergies v1.9.1 Gas buyer and supplier website upgrade and merge the supporting product documentation into my existing working project. The extracted Litrava-reference-1.9.1 folder containing GAS_BUYER_SUPPLIER_PROMPT.md is read-only reference material. Make changes only to the working application repository. If you cannot identify the target or read the reference, ask for the missing path before changing anything.

Inspect the current working tree, local instructions, STATUS.md, existing app milestones, website routes, tests and build tools. Preserve M0–M5 and all later work, uncommitted edits, existing app features, migrations, authentication, payment rules, API contracts, data, environment and deployment settings. Do not restart M0, reset Git, overwrite my checkout or replace my local status with the kit's status. This task covers the marketing website, documentation, preview and tests only.

Read the reference docs/GAS_MARKETPLACE.md, docs/GAS.md, PRD.md §21 and §§46–48, requirements.csv, GAS_BUILD_PROMPTS.md and website/qa/CHECKS.md. Study website/index.html, style.css, story.js, demo.js, gas.js, energy.js and assets/gas.webp. Use source files and adapt to the actual stack, including React or Next.js if present. Extend the existing homepage. Do not embed the portable HTML, create a duplicate site or connect the examples to live systems.

Implement the following.

1. Keep the Double L, navy and lime, existing local imagery, native reversible scrolling, desktop and mobile menus, reduced motion and keyboard access. Keep Diesel → Gas → Fleet → Aviation, with Gas clearly marked Planned. If Gas is missing, add the v1.8 foundation from the reference, including the LPG image, direct navigation and the editable energy calculator. Preserve other approved local design work. Make Gas reachable from For suppliers, Get started, FAQs and Ask Litrava.

2. In the desktop Gas dropdown and mobile Gas disclosure, use the four labels below in order. Mark the first three Coming Soon as non-interactive rows. Enable only Compare Energy Costs, opening the local calculator. Follow GAS_DROPDOWN_PROMPT.md. Under Explore Gas provide four prominent buttons labelled Find a Gas Supplier, Become a Gas Supplier, Manage My Gas Business and Compare Energy Costs. Keep the six gas service explanations, sample LPG invoice, Abuja research and existing energy examples. The first three actions open role-specific local previews and interest notes.

3. Buyer preview. Start in Private Network with an existing supplier. Marketplace shows new suppliers only. Hybrid combines both. Require explicit buyer opt-in for alternatives. Exclusivity blocks them and clears consent. Never broaden the audience on failure. Show comparable delivered ₦/kg and totals, private invitations, versioned negotiations, recurring requests, payment and dispute review. For 20 t at ₦990,000/t plus ₦300,000 freight show ₦20.1m. The eligible new alternatives are ₦20m and ₦20.2m. No automatic selection.

4. Supplier preview. Show the proposed identity, evidence, service area, capacity, activity and expiry checks. Demonstrate pending, eligible, expired and out-of-area states. Discovery starts off. Only eligible and opted-in samples show a fictional opportunity and the supplier’s own quote. Keep rival bids out of this view. Include inviting existing buyers, private pricing, customer statements, agreed credit exposure, overdue versus disputed balances, sales and demand forecasts.

5. Management preview. Reproduce the five-plant Lagos example, 20,000 kg combined target gap, branch selection, Ikeja review in 1.5 days and missing-evidence suppression. Explain inventory, transfers, daily sales, receipts, profit per kg, weighbridge reconciliation and reorder suggestions. Keep approvals and site allocations separate. Confirm the sample 350 kg difference yields ₦350,000 under review.

6. Both invitation directions must explain independent confirmation, site-scoped access, existing contracts, exclusivity, credit terms and free participation for all suppliers. Use local draft notes only. Preselect buyer, supplier or operator, require acknowledgement, clear on change, discard, navigation or close. No contact collection, storage, tracking of entries, requests, messages, document uploads, real verification, registrations, matching, quotes, orders, payments, lending or backend activation. Use only fictional data. Independent suppliers sell and arrange delivery. The proposed first pilot remains Lagos prepaid diesel. Abuja remains research.

7. Merge PRD v0.21 additions GS17–GS28 and the relevant plan, gas operating specification, website docs, build prompts, test notes and decision record by ID. Keep existing IDs, statuses, evidence and unrelated local requirements. Leave new application work deferred. If an ID already means something different, preserve it and report the conflict. Do not hard-code the reference count over a customised tracker. Do not replace locally revised Word or PDF documents with stale snapshots. Update public asset lists and tests. Never publish private files or serve the repository root.

8. Implement and run the relevant tests. For the reference layout, build with python website/tools/portable.py and run node tools/verify_gas_site.cjs, python tools/verify_kit.py and python tools/verify_brand.py. Port the checks if the project uses another structure. Test phone portrait, short landscape and desktop, all four actions, exclusivity, consent resets, expiry, draft clearing, keyboard, focus, reduced motion and reverse scrolling. Regression-test Diesel, Fleet, Aviation, both invitation directions, Enterprise, LPG receipts and lower/equal/higher energy costs. Run existing relevant app checks without destructive database changes. Report any unavailable environment accurately.

Complete the edits now. Return changed paths, test results, remaining gaps and the local preview command or URL. Include desktop and mobile screenshots where available. Do not commit, push, deploy or start deferred application milestones.
```

## Quick acceptance check

Choose **Gas → Explore Gas → Find a Gas Supplier → Hybrid**. Enable alternatives, then select exclusive supply. The other offers must disappear. In the supplier example, choose eligible and opt in, then switch to expired. The sample opportunity must disappear. In the plant example select Ikeja, then test missing readings. The 1.5-day forecast must disappear.

For subsequent application work, use the separate stage prompts in GAS_BUILD_PROMPTS.md only when that stage has been selected.
