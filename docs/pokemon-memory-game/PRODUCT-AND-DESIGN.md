# Pokémon Evolution Memory — product & design requirements

Fan game (non-commercial). Not affiliated with Nintendo, GAME FREAK, or The Pokémon Company.

## Product truth

- Two players, same device (hot-seat).
- Classic memory matching; pairs are Pokémon species (animated sprites on reveal).
- On match: Pokémon GO–inspired evolution sequence on a center stage, then evolved form flies to the active player’s collection rail.
- MVP: 4×4 grid (8 pairs), curated evolution lines.
- Hosting: Cloudflare Pages (static SPA).
- Monetization (later): browser video ads (IMA) between rounds—not during play or evolution.

## Audience

Primary: **children** (~6–12) playing with a parent or sibling.

Implications:

- Large touch targets, obvious turn feedback, minimal reading.
- Cheerful color and motion without sensory overload.
- No dark “gamer” UI, no SaaS/marketing page patterns, no AI-slop tells (eyebrows above headings, gradient text, glass decoration, emoji icons).

## Responsive layout (required)

Design and implement for **three classes** from day one; verify in browser at fixed widths and real devices when possible.

| Class | Viewport (CSS) | Layout |
| ----- | -------------- | ------ |
| **Mobile** | `max-width: 639px` | Single column: compact header (scores + turn) → **board** (max width, centered) → **active player rail** expanded → opponent rail collapsed or tab. Evolution stage = full viewport. |
| **Tablet** | `640px–1023px` | Portrait: same as mobile with slightly larger cards. **Landscape preferred:** board center, **left/right rails** for P1/P2 (narrow), touch-first spacing. |
| **Desktop** | `min-width: 1024px` | Three columns: P1 rail · board · P2 rail; header bar with game title and scores. Evolution stage centered over board (not full monitor unless chosen). |

### Breakpoint tokens

```css
--bp-tablet: 640px;
--bp-desktop: 1024px;
--bp-desktop-wide: 1280px;
```

### Layout rules

1. **Board** scales with `min(92vw, 92vh - header, --board-max)` on mobile; cap card size so rails remain visible without scroll when possible.
2. **Safe areas:** `env(safe-area-inset-*)` on header and bottom rails (notched phones).
3. **No horizontal page scroll** at any breakpoint (accept vertical scroll only on mobile if rails + board exceed viewport).
4. **Evolution stage:** fixed overlay; on mobile use `100dvh` and prevent body scroll while open.
5. **Ads (future):** full-screen layer; same safe areas; pause game audio; minimum 48px close/skip after policy delay.

### Touch & pointer

- Card hit area: **minimum 48×48 CSS px** (target **56px** on mobile for kids).
- Spacing between cards: **≥ 8px** mobile, **≥ 12px** tablet/desktop.
- `:hover` enhancements are optional; **active/pressed** states required for touch.
- `prefers-reduced-motion`: shorter flips, no particles, instant collect to rail.

## Kid-suitable color & visual direction

### Palette strategy (Committed / Full palette — not drenched neon)

Use a **limited set of named roles**; backgrounds stay calm so Pokémon sprites and evolution FX carry energy.

| Role | Intent | Example direction (tune in `DESIGN.md` when built) |
| ---- | ------ | ----------------------------------------------------- |
| **Sky** | Page background | Soft blue-green or warm cream-sky (`oklch` lightness ~94%) |
| **Grass** | Board felt / play surface | Muted green, not fluorescent |
| **Sun** | Accents, active player, CTAs | Warm yellow-orange (one primary action color) |
| **Berry** | Secondary highlights | Soft coral or magenta (sparingly) |
| **Ink** | Body text | Dark blue-gray, not pure black |
| **Cloud** | Cards face-down, panels | Off-white with subtle border |

Contrast: body text **≥ 4.5:1**; large headings **≥ 3:1**. Test score badges and turn chip on colored strips.

### Shape & type

- **Corners:** generous radius on cards and rails (friendly, tactile).
- **Display type:** rounded, high x-height (legible at large sizes for species names during evolution).
- **UI type:** simple sans, **16px minimum** body on mobile, **18px** preferred for labels kids read.
- **Icons:** drawn set (single stroke weight)—no emoji, no unicode substitutes.

### Motion

- Playful **ease-out** bounces on match (subtle), not infinite pulsing buttons.
- Evolution: GO-style flash/cocoon (hero); UI elsewhere stays quiet.
- One signature delight: optional **Hairline** figure on menu only (e.g. `Riffle` tray)—not behind the play grid (distraction).

## Design tool stack (anti-slop workflow)

Use in this order when implementing the app (separate repo or `apps/pokemon-memory/`).

| Tool | Role for this game |
| ---- | ------------------ |
| **Hallmark** | Optional **menu/landing** shell (how to play, start); run `sloplint --render` before ship. Skip for in-game HUD if React-only. |
| **Unslop** | Audit **Operate** surfaces (game screen, modals): spacing grid, color discipline, copy, motion. Apply passes after first playable build. |
| **Impeccable** | `init` → `PRODUCT.md` / `DESIGN.md`; `audit` (a11y, responsive); `animate` for evolution timing contract. |
| **Astryx** (`@astryxdesign/core`) | Accessible **buttons, dialogs** (rules, parent gate), theme via **CSS variables** mapped to kid palette. Requires **React 19+**. |
| **21st MCP** | **Search** for patterns (game HUD, score chips)—adapt, do not paste default Tailwind marketing blocks. |
| **Hairline** | Menu/empty-state polish only; theme tokens aligned to `--hairline-*` and kid palette plate color. |

### Kid-specific sloplint / unslop checks

- No shouty ALL CAPS labels.
- No fake “signup” or email capture on a kids game.
- No low-contrast pastel text on pastel backgrounds.
- Turn indicator understandable **without reading** (color + avatar slot + arrow).

## States to design (all breakpoints)

- Start / player pick (optional P1 name color).
- Playing (turn highlight).
- Evolution stage (input locked).
- Game over (winner, rematch).
- Loading sprites (skeleton cards, not blank flash).
- Error loading asset (friendly message, retry).
- Reduced motion variant.

## Technical notes

- **Framework:** Vite + React 19 + TypeScript; CSS modules or variables-first global tokens.
- **Sprites:** PokéAPI / sprites CDN; preload on game start.
- **Evolution VFX:** Canvas layer + CSS (GO-inspired timeline ~4s MVP).

## Definition of done (responsive + kids)

- [ ] Playable complete game at **390×844**, **768×1024** (portrait + landscape), **1280×800** without layout breaks.
- [ ] All interactive targets ≥ **48px** (mobile cards ≥ **56px**).
- [ ] Palette passes contrast for text/UI; evolution readable on dim overlay.
- [ ] `prefers-reduced-motion` path tested.
- [ ] Unslop or Hallmark sloplint run on shipped HTML/CSS/React CSS with zero Floor-tier failures.