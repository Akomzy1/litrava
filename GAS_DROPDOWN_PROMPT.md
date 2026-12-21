# LitravaEnergies v1.9.1 • Gas dropdown

Keep your current VS Code project open. Extract the updated ZIP separately and add its LitravaEnergies folder to the workspace as a reference. Paste the following block into Codex.

```text
Update the Gas navigation on my existing LitravaEnergies marketing website. Use the extracted v1.9.1 folder containing GAS_DROPDOWN_PROMPT.md as a read-only reference. Inspect the working tree and existing website components first. Preserve all local work, M0–M5 and later milestones, branding, mobile layout, native scrolling, the Gas chapter and all existing examples. No backend, authentication, migrations, transaction, milestone or deployment changes.

In the main desktop navigation, make Gas a dropdown. In the mobile menu, make Gas expandable. Share the same four labels and availability rules in exactly this order.

1. Find a Gas Supplier — Coming Soon
2. Become a Gas Supplier — Coming Soon
3. Manage My Gas Business — Coming Soon
4. Compare Energy Costs — enabled

Show Coming Soon as readable text beside each of the first three. They are informational rows with no links or active controls. The fourth opens the working local calculator directly and carries no Coming Soon label. If the calculator is missing, port the local illustration from the supplied website/energy.js and matching UI. Keep the calculator fictional and local. Do not enable gas orders, registrations, document uploads, live pricing, data storage or submissions.

Preserve direct chapter navigation and the separate Explore Gas examples. Mark those three examples Coming Soon and keep them clearly labelled as previews. Use the Double L, deep navy and lime. Follow the reference website/index.html, style.css, gas.js, demo.js and tools/verify_gas_site.cjs. Adapt them to the existing framework. Do not replace the checkout or embed the standalone HTML.

Support click, keyboard and touch. Expose expanded state. Let Escape close the desktop list and return focus to Gas. Close on outside click. Check that mobile rows wrap without clipping and the enabled item works. Run the relevant build and checks, including the four labels, three status badges, one active calculator, sample result and regression checks. For the static reference layout run python website/tools/portable.py and node tools/verify_gas_site.cjs. Report changed paths, checks and the local preview command. Do not commit, push or deploy.
```

If you also need the earlier buyer, supplier and plant examples, use the [full upgrade prompt](GAS_BUYER_SUPPLIER_PROMPT.md) with this v1.9.1 kit.
