# VT unslop report

Preview: theme 195798696215, kit product, `?view=voltairs`. Screens: `docs/vt-screens/round-0/` (390 and 1440 px, full page plus one image per section).

## Tools used

- **UI unslop tool:** the `unslop:unslop` skill (plugin `unslop@heydamir`). It is an audit and redesign guide, with no automated audit command. I applied its audit signs (`references/signs.md` rules as summarised in the skill: spacing grid, color, icons, copy, type, layout, details, visuals, motion) by hand to the new `vt-` files and the rendered preview.
- **Skill rules overridden by your hard rules:** its "set a new direction and wait" step (your brief says continue without waiting), generated hero scenes (rule 7), a new accent or type family (rules 3 and 6), copy rewrites (rules 1 and 6), and trailing-period removal on the B9 defaults (your exact text wins).
- **Prose voice tool:** not used. No `/unslop` voice tool is installed.
- **Screenshots:** Playwright, local Chromium. Page width 390 and 1440. No horizontal page scroll at either width, one `h1`.

## Round 0 findings

| # | Slot | Finding | Severity | Source | Fix plan |
| --- | --- | --- | --- | --- | --- |
| 1 | B2 steps (1440) | Card 1 shows a large empty gap between the number and the title, so the three titles do not line up. Cause: grid rows stretch to the tallest card. | high | checklist (M5, details) | `align-content: start` on `.vt-step` |
| 2 | B9 guarantee | Small print touches step 3 with no gap. `.vt-sec p { margin: 0 }` beats `.vt-guarantee__print`. Same bug hides the top margin of the FAQ contact line and the cross-sell price. | high | checklist (M5) | Zero-specificity reset with `:where(.vt-sec) p` |
| 3 | B4 fit (1440) | 4 cards in a 3-column grid leave one orphan card and a dead right-hand corner. | medium | unslop tool (layout) | 2-column grid for the fit cards |
| 4 | B5 compare | Column 2 is a solid gold slab down the full table. It is the loudest thing on the page, louder than the buy button, which breaks M2 (one primary action color). | medium | checklist (M2) | Gold on the header cell only. Body cells get a light tint of gold. |
| 5 | All Zone B | Steps, fit cards and proof cards share one white card with the same border. Reads as the generic icon-card grid named in `PRODUCT.md` anti-references. | medium | unslop tool (template check) | Keep the numbered cards (spec), but give fit and proof cards no border and a cream or white fill by section, so card types differ. Steps keep the border. |
| 6 | CSS | Hard-coded `#fff` and `#000` in `vt-pdp.css` instead of theme variables. | low | unslop tool (color) | Use `--vt-white` and `--color-foreground` |
| 7 | A3 notice (390) | Three short paragraphs in one box push the BundleX offer down. Price and offer are visible at the fold, but only just. | low | checklist (M1) | No change. The content is the store's own. Suggest shortening `vtx.notice` to 2 lines. |
| 8 | A4 BundleX | Red "SAVE $10 + FREE BAG" badges and a second red price color come from BundleX, not the template. | medium | checklist (M2, M4) | Not touched (rule 9). BundleX settings to change are listed in the final report. |
| 9 | M1 sticky bar | A sticky add-to-cart bar is visible at the bottom of the page. It comes from the theme or an app, not from this template. | info | checklist (M1) | None. M1 passes. |
| 10 | B7 / B10 | Both slots render nothing (0 px). This is correct: no reviews, and `vtx.cross_sell` is empty. | info | checklist (M6, M9) | None. M9 stays open until cross-sell is set. |
| 11 | Notice edge | Gold edge on cream has about 1.4:1 contrast. It is decorative. The text carries the meaning. | low | checklist (M7) | None |

Checked and fine: no gradients, glows, emoji, uppercase tracked labels, pulsing motion or exclamation marks in the new files. One `h1`, h2 per section, h3 per card. FAQ rows are 52 px tall. All new tap targets are at least 44 px. The table scrolls inside its own box.

## Round 1 (fixes pushed to the same preview theme)

| # | Result |
| --- | --- |
| 1 steps alignment | Fixed. Number, title and body line up in all three cards (`docs/vt-screens/round-1/1440-vt_steps.png`). |
| 2 margin reset | Fixed with `:where(.vt-sec) p`. Guarantee small print and the FAQ contact line get their top margin. |
| 3 fit grid | Fixed. Fit cards use 2 columns on desktop, so 4 cards fill 2 rows. |
| 4 compare highlight | Fixed. Gold only on the header cell, light tint in the body cells (`round-1/390-vt_compare.png`). |
| 5 card sameness | Fixed. Steps keep a bordered card, fit cards are plain white, proof cards get a navy top rule. |
| 6 hard-coded colors | Fixed. `--vt-white` and `--color-foreground`. |
| 7, 8 | Open by design: notice length is content, BundleX badges are app settings (see final report). |

Round 2 was not needed: nothing high or medium remains in the template.

## Round 2 (offer block added, polish mode)

Direction (derived from the page, not invented): **Product:** a compression kit for carry-on-only travellers. **Character:** plain, exact, a little wry. **World:** packed luggage, airport counter. **Moments:** the before/after slider (B1) and the offer card with its free gifts. **Signature:** the dark gift panel under a selected offer. Brand colors, Urbanist and the red ribbon (taken from the BundleX widget the owner approved) were kept.

| # | Slot | Finding | Severity | Fix | Result |
| --- | --- | --- | --- | --- | --- |
| 1 | A4 offer (390) | Ribbon covered the per-kit pill on the 2-kit card | high | Reserved a 28 px top band on cards with a ribbon | Fixed (`round-3/390-main.png`) |
| 2 | A4 offer | Ribbon text 10 px, below the 11 px floor | medium | 11 px | Fixed |
| 3 | A4 offer | Offer sat 8 px under the benefits list (grouping unclear) | medium | 8 px margin on top of the theme gap | Fixed |
| 4 | Buttons | Black 1 px rim around navy buttons (theme border color) | low | Border follows the button fill | Fixed |
| 5 | Zone B | Headings, card titles and FAQ questions at weight 700 against a regular-weight product title | medium | Weight 600, hierarchy from size and color | Fixed |
| 6 | Prices | Figures not tabular | low | `tabular-nums` on offer prices and the table | Fixed |
| 7 | A4 | Red ribbon and sale price are a second accent next to navy and gold | info | Kept (matches the old widget). Colors are block settings `ribbon_color` and `sale_color` | Open by choice |
| 8 | B3 specs | Lines mix label and value ("Shell: nylon ..."), so scanning is slow | low | Content, not code: split into label and value in `vtx.specs` | Suggestion |
| 9 | Pricing | Card total was 1 cent off the cart (discount rounded up, Shopify rounds down) | high | Floor in Liquid and JS | Fixed |
