# Dashboard style guide

Rules for every dashboard in this repo. `/dashboard-design`, `/dashboard-build`,
`dashboard-lint` and `dashboard-reviewer` all apply them. Installed cards and their
styling tiers are in [dashboard-catalog.md](dashboard-catalog.md). The lint allowlist is
[installed-cards.yaml](installed-cards.yaml).

## 1. Devices and layout classes

| Device | CSS viewport (W×H) | Layout class | Users |
| --- | --- | --- | --- |
| Apolosign 15.6" wall tablet, landscape, Companion app | 1715×965 | wide | Kevin, Jordan, guests |
| Galaxy S24+, Companion app, portrait | 384×798 | narrow | Kevin, Jordan |
| 4K desktop at 150% scaling, maximised browser | 2372×1294 | wide | Kevin |

- **wide** = 1024px or wider. **narrow** = below 1024px.
- Content is the same on every device. Only the layout changes.
- Review every change at all three sizes above. Don't use generic presets.

## 2. Tokens

The `Carbon` theme ([themes/carbon.yaml](../../themes/carbon.yaml)) defines every token.
(The token prefix `--wn-` is kept from the earlier Walnut theme, which stays in
`themes/walnut.yaml` for rollback.)
Cards and templates reference tokens only, never literal colours or fonts. Lint rejects
colour literals outside `themes/`.

| Token | Purpose | Value |
| --- | --- | --- |
| `--wn-surface` | Card fill (opaque, Material elevation 1) | `#1e1e1e` |
| `--wn-surface-strong` | Emphasised tile / pop-up / dialog fill (elevation 8) | `#2c2c2c` |
| `--wn-border` | Hairline tile border | `rgba(255, 255, 255, 0.08)` |
| `--wn-text` | Primary text (white) | `#ffffff` |
| `--wn-text-secondary` | Secondary text | `rgba(255, 255, 255, 0.70)` |
| `--wn-text-disabled` | Disabled / unavailable | `rgba(255, 255, 255, 0.50)` |
| `--wn-accent-blue` | Accent: primary / cool / info | `#90caf9` (primary-color) |
| `--wn-accent-gold` | Accent: "on" (lights, switches, fans) | `#ffca28` (amber) |
| `--wn-accent-tan` | Accent: secondary / other zones | `#ce93d8` (accent-color) |
| `--wn-ok` | Status: good | `#66bb6a` |
| `--wn-warn` | Status: attention | `#ffa726` |
| `--wn-alert` | Status: problem | `#ef5350` |
| `--wn-rgb-ok` / `--wn-rgb-warn` / `--wn-rgb-alert` | RGB triplets for tints: `rgba(var(--wn-rgb-warn), 0.2)` | `102, 187, 106` / `255, 167, 38` / `239, 83, 80` |
| `--wn-radius` | Tile corner radius | `12px` |
| `--wn-gap` | Inner padding / gap unit | `14px` |
| `--wn-touch-min` | Minimum touch target | `48px` |
| `--wn-icon-size` | House-template icon size | `28px` |
| `--wn-font` | Font family (sans-serif) | `Roboto` (bundled with HA), then system sans-serif |
| `--wn-font-xs` … `--wn-font-xl` | Type scale (5 steps) | `12 / 14 / 16 / 20 / 28px` |

When a card needs an RGB triplet (e.g. Mushroom `--rgb-*`), the theme defines it next
to the token, and cards use `rgba(var(--rgb-…), alpha)`. Lint allows that pattern.

## 3. Card preference order

Use the first option that can do the job:

1. **Built-in cards**: `tile` (with `features`), `heading`, badges, `entities`, `markdown`, and so on.
2. **Mushroom** (`custom:mushroom-*`): it follows the theme through `--mush-*`.
3. **House templates**: `custom:button-card` with `template: wn_*` from
   [dashboards/components/button_card_templates.yaml](../../dashboards/components/button_card_templates.yaml).
   A new repeated pattern becomes a new `wn_*` template, never copy-pasted card YAML.
4. **Other installed cards**: only when 1–3 can't do it (camera, calendar, radar, Spotify…).
   Name the reason in the design note.

A new HACS install is allowed, but the design note must propose it explicitly and Kevin
must approve it. After installing, add it to `installed-cards.yaml` and the catalogue.

## 4. `card_mod` policy

- Allowed only on **tier-D** cards (`card_mod: allowed` in `installed-cards.yaml`). Lint
  reports every use as a warning, and every other use as an error.
- Values must be `var(--wn-*)` / `var(--…)` tokens. No literals.
- Global styling (card surfaces, fonts) lives in the theme's `card-mod-theme` blocks, not on cards.
- A deliberate colour that has to stay literal (e.g. a calendar's per-calendar colour
  config) needs a trailing `# lint-ignore: hardcoded-color` and a reason in the design note.

## 5. Layout

- **Default:** `type: sections` views, `max_columns` chosen for the desktop (2372 wide),
  sections sized with `column_span` and cards with `grid_options`.
- **Device-specific cards:** use visibility conditions.
  - narrow only: `visibility: [{condition: screen, media_query: "(max-width: 1023px)"}]`
  - wide only: `visibility: [{condition: screen, media_query: "(min-width: 1024px)"}]`
  - The same entity must not be shown twice on one device.
- **Exact placement** (a mockup needs fixed areas): layout-card `custom:grid-layout` view
  with `grid-template-areas` and a `mediaquery:` block for `(max-width: 1023px)`.
- Every view has a stable `path` (lint warns otherwise).
- Phone: a single column, no horizontal scroll, the most-used controls in the top two
  screens. Pop-ups (Bubble Card `pop-up` or browser_mod) for detail.
- Desktop: avoid stretched tiles. Cap the width with `max_columns` or empty columns rather
  than full-width cards.

## 6. Readability and touch

- Every tappable element on the tablet and phone is ≥ `--wn-touch-min` (48px) in both
  dimensions.
- On/off tiles (lights, switches) use `tap_action: toggle` so the whole ~56px tile is the target. Put `icon_tap_action: more-info` on the smaller icon for details.
- No action reachable only by long-press or double-tap on the tablet. Guests won't find it.
- Tablet body text ≥ `--wn-font-md`, and key status (alarm, doors, who's home) ≥ `--wn-font-lg`,
  so it reads from across the room.
- Text and status colours on `--wn-surface` must reach WCAG AA (4.5:1). A card with a
  translucent fill must reach it over the lightest part of the background, not the average.
- View badges are glance-only: give them `tap_action: none`, because they're about 34px tall and too small to read from across a room. Key status (alarm, doors, who's home) goes in a `wn_status` or `wn_alert` card, never only in a badge.
- Status meaning never relies on colour alone: pair `--wn-ok/warn/alert` with an icon or word.

## 7. Component index

House templates live in `dashboards/components/button_card_templates.yaml`. Each sets
`template: wn_base` (directly or through another `wn_*`).

| Template | Purpose | Parameters (`variables:`) |
| --- | --- | --- |
| `wn_base` | Base for all house buttons: section-grid sizing, 48px minimum, token typography. Card surface comes from the theme. Set `rows: auto` in each card's `grid_options` (section mode defaults to 2 rows, 120px). | none |
| `wn_alert` | Full-width status banner for a binary entity: warn styling when `on`, ok styling when `off`. Set `entity`, `name`, `label`. | none |
| `wn_status` | Key status readable across the room: small name above the state at `--wn-font-xl`. Set `entity` and `name`. Tap opens more-info. | none |
| `wn_action` | One-tap action button, highlighted while the entity is in a given state. Set `entity`, `name`, `icon`, `tap_action` (and `confirmation`) on the card. | `active_state` |
| `wn_notice` | Attention notice: icon and a short label. Show it with a `visibility` condition. | `tone` (`warn` default, or `info`) |
| `wn_carrier` | Package counts for one carrier, dimmed when both are 0. Set `name`. | `transit`, `delivered` (entity IDs), `logo` (image path) |
