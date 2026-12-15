# Double L asset map

Use [the standards](../BRAND.md) and [the prompt collection](../DESIGN_PROMPTS.md). The master artwork is in logos/. Filenames ending in lime include white lettering where applicable and belong on navy. Navy versions belong on light backgrounds. White versions are for one-colour reproduction on dark surfaces.

| Folder or file | Contents |
| --- | --- |
| logos/ | Horizontal, stacked and symbol versions in lime, navy and white, plus a rounded app tile. SVG masters and PNG exports share the same names. |
| icons/ | Full-bleed 192 and 512 px PNGs for the planned PWA. Use app-* for ordinary icons and maskable-* for OS cropping. |
| fonts/ | Local WOFF files for DM Sans, DM Mono and Playfair Display italic, with their licence notices |
| fonts.css and tokens.css | Font declarations and CSS custom properties for the application |

A website icon and a PWA icon serve different uses. Reserve the rounded tile for the browser and presentation mockups. The PWA exports have square corners and the maskable pair has a smaller central symbol for cropping. Copy these icons to public assets at M0 or M7 and verify installation when that milestone is implemented.

In the complete project, edit the master files only after approval. Update the matching PNG exports and the app tiles when changing geometry. Run `python tools/sync_brand.py` in the root to copy the selected logo aliases, fonts and tokens and regenerate the website preview. Run `python tools/verify_brand.py` and `python tools/verify_kit.py`. Inspect the result on paper and navy. The PDF is an edition of the guide and needs a new export when the identity changes.
