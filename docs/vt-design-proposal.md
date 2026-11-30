# Voltairs product page template: design proposal

Template: `templates/product.voltairs.json`. Branch: `vt-template`. Nothing here is live.

## Brand values read from the theme

Source: `config/settings_data.json`, `PRODUCT.md`.

| Role | Value | Where it comes from |
| --- | --- | --- |
| Navy (headings, primary button) | `#03275b` | `foreground_heading` and `primary_button_background` of scheme `fd09e12e` (white) and `cae25dfa` (cream) |
| Cream (alternate section, boxes) | `#efeeeb` | background of scheme `cae25dfa`; `--vt-cream` |
| Gold (highlight only, never an action) | `#fdc656` | `PRODUCT.md`; `--vt-gold` |
| Typeface | Urbanist (all four font slots) | `type_*_font` = `urbanist_n4` |

No second navy was found. The theme's other color schemes (blue `#223edc`, green `#27b046`, `#c3cca6`) are not used by this template.

## Color roles

- **One primary action color: navy.** It is the theme's own primary button color (`--color-primary-button-background`). Used for buy buttons, the cross-sell button, step numbers.
- **Gold: highlight, never an action.** Compare table column 2 and the notice box edge.
- **Cream:** alternate section scheme, notice box, guarantee block, "not for you / not tested" boxes.
- **White:** cards and table surface.
- Text is black on white and cream, navy for headings. Navy on gold is about 8:1, navy on cream is about 11:1.

## Type scale (4 sizes)

| Token | Mobile | Desktop | Use |
| --- | --- | --- | --- |
| `--vt-fs-h2` | 24 px | 32 px (clamp) | section heading (h2) |
| `--vt-fs-h3` | 18 px | 18 px | card titles, FAQ questions, box labels (h3) |
| `--vt-fs-body` | 16 px | 16 px | body text, lists |
| `--vt-fs-small` | 14 px | 14 px | notice, checklist, table, small print |

Body lines are capped at `70ch`.

## Spacing scale

`--vt-s1` 4 px, `s2` 8, `s3` 16, `s4` 24, `s5` 40, `s6` 64. Section padding: 40 px mobile, 64 px desktop. Side gutter is the theme's `--page-margin`.

## Layout

**Mobile (390 px)**: one column, full bleed sections that alternate white and cream.

**Desktop (1440 px)**: Zone A is the theme's `product-information` section: media left, buy box right, equal columns, buy box sticky. Zone B is one reading column, max width 1100 px. Steps, fit cards and proof cards flow into 2 to 3 columns. Specs are 2 columns.

## Mobile wireframe (390 px)

```
ZONE A: BUY BOX (existing product-information section)
+--------------------------------------+
| [ media gallery ]                    |
+--------------------------------------+
| A1  <h1> Product title               |
| A2  (v) benefit 1                    |
|     (v) benefit 2                    |
|     (v) benefit 3                    |
|     (v) benefit 4                    |
| A3  | Notice box (cream, gold edge)  |
| A4  Price (BundleX output)           |
|     Variant picker / BundleX offer   |
| A5  [ Add to cart ]   (navy)         |
|     (v) checklist line 1             |
|     (v) checklist line 2             |
|     [VISA][MC][PayPal]...            |
+--------------------------------------+

ZONE B: DETAILS (one section per slot, white / cream alternate)
+--------------------------------------+
| B1  <h2> Does it really work?        |
|     [ native video, controls ]       |
|     [ before/after slider, optional ]|
+--------------------------------------+
| B2  <h2> How it works                |
|     (1) Step title                   |
|         Step body                    |
|     (2) ...                          |
+--------------------------------------+
| B3  <h2> Specs and what is in the box|
|     spec line ---------------------- |
|     spec line ---------------------- |
+--------------------------------------+
| B4  <h2> Is this for you?            |
|     [ fit card ] [ fit card ]        |
|     | Not for you if  ...            |
+--------------------------------------+
| B5  <h2> Why not the other options?  |
|     +--scrolls sideways in its box-+ |
|     |        | Ours | B    | C     | |
|     | label  | gold | ...  | ...   | |
|     +------------------------------+ |
+--------------------------------------+
| B6  <h2> What we tested              |
|     [ proof card ] [ proof card ]    |
|     | What we did not test  ...      |
+--------------------------------------+
| B7  (empty until reviews >= 5)       |
+--------------------------------------+
| B8  <h2> Questions before you buy    |
|     Question  v                      |
|     Question  v                      |
|     Questions? Email info@...        |
+--------------------------------------+
| B9  Take it on a real trip first.    |
|     body text                        |
|     (1) email us  (2) address        |
|     (3) refund                       |
|     small print                      |
+--------------------------------------+
| B10 <h2> cross-sell text             |
|     [ image ] title / price          |
|     [ View product ]                 |
+--------------------------------------+
```

## Zone B slots and the buyer question each answers

| Slot | Section file | Buyer question | Default heading (section setting) |
| --- | --- | --- | --- |
| B1 | `vt-proof-media` | Does it really work? | Does it really work? |
| B2 | `vt-steps` | Is it easy? | How it works |
| B3 | `vt-specs` | Will it fit my needs? | Specs and what is in the box |
| B4 | `vt-fit` | Is it for me? | Is this for you? (box: Not for you if) |
| B5 | `vt-compare` | Why not the other options? | Why not the other options? |
| B6 | `vt-proof` | Can I trust the claims? | What we tested (box: What we did not test) |
| B7 | `vt-reviews` | Do other buyers like it? | What other buyers say (shown at 5+ reviews) |
| B8 | `vt-faq` | What about my doubt? | Questions before you buy |
| B9 | `vt-guarantee` | What if it does not work? | Take it on a real trip first. |
| B10 | `vt-cross-sell` | What else do I need? | from `vtx.cross_sell_text` |

Zone A blocks: A2 `vt-benefits` (what changes for me), A3 `vt-notice` (what must I know), A5 `vt-checklist` (what is my risk).

## Component styles

- **Benefit list / checklist:** navy stroke check icon (inline SVG, 20 px), one item per row, 16 px (benefits) and 14 px (checklist). No bullets, no cards.
- **Notice box:** cream background, 4 px gold left edge, 14 px text, right corners rounded 10 px.
- **Step cards:** white card, 1 px `--color-border` line, navy numbered circle, h3 title, body. Stacked on mobile, grid on desktop.
- **Specs list:** plain rows with hairline dividers. 1 column mobile, 2 columns desktop.
- **Fit cards / proof cards:** same white card as steps, no icons. The "not for you" and "not tested" boxes are cream with a 4 px navy left edge, so they read as honest caveats and not as cards.
- **Compare table:** scrolls sideways inside its own bordered box (the page never scrolls sideways), first column sticky. Column 2 has a gold fill. Header row navy text.
- **FAQ accordion:** native `<details>/<summary>`, 52 px minimum row height, a CSS chevron that rotates, hairline dividers. No JavaScript.
- **Guarantee block:** cream panel, h2, body, three numbered steps (navy circles), small print.
- **Cross-sell card:** white card, square image, h3 title, price, one navy pill button.

## Rules this design follows

- No product copy in code. Every product string comes from a `vtx.*` metafield. Global labels and the guarantee text live in section settings.
- No badges, stars, ratings, countdowns or invented numbers. B7 stays empty below the review threshold.
- All CSS is in `assets/vt-pdp.css`. Reuses `--color-*`, `--font-*`, `--page-margin`. No new JavaScript.
