# Dashboard catalogue

Inventory of every frontend building block installed on the live instance, how each
one takes styling, and where it's already used. Skills and agents that design or build
dashboards **must read this first** and only propose cards listed here (or built-ins).
Suggesting a new HACS install is allowed, but call it out explicitly as a new dependency.

- Snapshot taken: 2026-11-23 from HACS (Marketplace 2026.11.1) + Lovelace resources.
  Pruned 2026-12-04: every card no dashboard used was uninstalled (floorplan, gauge-card-pro,
  clock-weather, Foundry, vacuum, vertical-stack-in-card, secondaryinfo/template-entity-row,
  config-template, Mushroom, Bubble, mini-graph, advanced-camera, Mail & Packages,
  simple-swipe) and the orphaned `/local/sunset-predictor-card.js` resource deleted.
  Reinstalling any of them is a new HACS install and needs approval.
- Lovelace mode: **storage** (dashboards live in `.storage`, edited via UI or ha-mcp, not in this repo).
- Refresh: re-run `ha_get_hacs_info(action="search", installed_only=True, category="plugin")`
  and `ha_config_list_dashboard_resources()` and diff against this file.

## Dashboards today

| url_path | Views | Theme | Notes |
| --- | --- | --- | --- |
| `home-dashboard` (YAML: `dashboards/home.yaml`) | Home, Entertainment, Map, Deliveries (all sections) | `Carbon` (view-level) | Redesign of 2026-11-24. Not in storage: edit the YAML. |
| `security-dashboard` (YAML: `dashboards/security.yaml`) | Overview, Cameras, Sensors (all sections) | `Carbon` (view-level) | Redesign of 2026-12-03. Read-only: no arm/disarm controls. Sensors sections use `background: true` (fill from `--house-section`). The old storage `dashboard-security` is deleted after deploy (backup kept outside the repo). |
| `calendar-dashboard` (YAML: `dashboards/calendar.yaml`) | Month, Daily, Yearly To-Do (all sections) | `Carbon` (view-level) | Redesign of 2026-12-02. Read-only (Google Calendar can't be edited from HA). The calendar colours are also copied into `home-dashboard`'s atomic-calendar `card_mod`. The old storage `dashboard-calendar` was deleted on 2026-12-03 (backup kept outside the repo). |

## Themes (`themes/`)

| Theme | Source | Notes |
| --- | --- | --- |
| **Carbon** | repo (`themes/carbon.yaml`) | **The house theme** (since 2026-12-02): dark-only, CSS carbon-fiber background, opaque Material dark cards, Roboto, blue primary with amber for "on". All tokens (`--house-*`) are listed in the style guide. Applied to `home-dashboard`, `calendar-dashboard` and `security-dashboard` (view-level). |
| Walnut | repo (`themes/walnut.yaml`) | House theme 2026-11-23 to 2026-12-02: walnut photo, frosted tiles, Inter. Kept for rollback; it defines the same `--house-*` tokens. |
| Warm Home | repo | Replaced by Carbon; no dashboard uses it since the Security redesign (2026-12-03). The screenshot engine's account still has it selected. |
| Luxury Gold, Material You, Soft Pastel | repo | Unused. |
| nordic, nordic-blue | HACS (coltondick/nordic-theme-main) | Unused. |

Backend default theme is `Carbon` (since 2026-12-04); no dark theme configured.

## Styling model: who owns which style

This is the root of the "inconsistent UI" problem. Every card falls into one of these:

| Tier | Mechanism | Cards |
| --- | --- | --- |
| **A. Theme-native** | Reads standard HA vars (`--ha-card-*`, `--primary-color`, `--state-*`, fonts) | Built-ins (tile, heading, entities, glance, markdown, badges), TrashCard |
| **B. Own var namespace** | Exposes its own CSS vars you can set *in the theme* | None installed since the 2026-12-04 prune (the `mush-*` / `bubble-*` vars in the themes are inert). |
| **C. Own config styling** | Style lives in each card's YAML (`styles:`, colour keys, templates) | button-card (`styles:` + dashboard-level `button_card_templates`), daylight-calendar (`colors`), simple-timer |
| **D. Opaque / shadow-DOM heavy** | Only reachable via `card_mod` with `$` shadow selectors; fragile across updates | SpotifyPlus card, atomic-calendar-revive, weather-radar, tracking-number-card |

Design rule of thumb: prefer tier A, centralise tier C via templates, use tier D
only where no alternative exists, and expect it to look "off-theme".

## Layout & structure

| Component | Type string | Ver. | Use for | Watch out |
| --- | --- | --- | --- | --- |
| Sections view (built-in) | `type: sections` | core | Default for every dashboard here. 12-col grid per section, `grid_options`, `column_span`, `max_columns`. Reflows by width automatically. | Limited control over *which* sections go where per device; use `visibility` (`screen`, `user` conditions) for that. |
| Sidebar / panel view (built-in) | `type: sidebar` / `panel` | core | Map + list; full-bleed single card (map, calendar). | Sidebar collapses to one column on narrow screens. |
| layout-card | `custom:grid-layout`, `custom:masonry-layout`, `custom:horizontal-layout`, `custom:vertical-layout` (views); `custom:layout-card` (card) | v2.4.7 | CSS-grid layouts with `mediaquery:` blocks — the strongest tool for truly *different* layouts per device (tablet vs phone vs desktop) in one view. `grid-template-areas` for mockup-faithful placement. | Replaces sections view (no drag-drop editing). `custom:layout-card` + `custom:grid-layout` used on Security → Sensors. |
| auto-entities | `custom:auto-entities` | v1.16.1 | Filter-driven lists (open doors, low batteries). Wraps any card. | Used on Security. Could replace the hand-maintained battery/tamper dicts. |
| browser_mod | integration + `custom:popup-card` | v3.4.2 | Per-device identity (each tablet/phone/desktop browser is an entity), popups, per-browser theme/sidebar/header hiding, kiosk-like control of the wall tablet. | Used for the Spotify popup. Only real way to make HA know *which device* is viewing. |
| card-mod | `card_mod:` key + theme `card-mod-*` | v4.2.1 | Escape hatch for any CSS. Theme-level `card-mod-card`/`card-mod-root`/`card-mod-view` give global rules. | Loaded via `frontend.extra_module_url` **and** as a resource. Per-card card_mod is the main source of drift today. |

## Controls & entity cards

| Component | Type string | Ver. | Tier | Use for | Notes |
| --- | --- | --- | --- | --- | --- |
| Tile (built-in) | `tile` | core | A | Default entity control; `features` (sliders, playback, etc.), `vertical`. | Used widely on Security/Entertainment. |
| button-card | `custom:button-card` | v7.0.1 (v7.1.1 pending) | C | Pixel-level custom tiles, `custom_fields`, JS `[[[ ]]]` templates, **`button_card_templates`** at dashboard root = reusable design components. `section_mode: true` for sections grids. | The house component library (`house_*` templates), used on Home and Security. |

## Data display

| Component | Type string | Ver. | Tier | Notes |
| --- | --- | --- | --- | --- |
| weather-radar-card | `custom:weather-radar-card` | v4.0.0 | D | Used on Home (NOAA, 320px fixed height). |

## Domain-specific

| Component | Type string | Ver. | Tier | Used? |
| --- | --- | --- | --- | --- |
| atomic-calendar-revive | `custom:atomic-calendar-revive` | v10.3.1 | D | Home view, styled with large card_mod block. |
| daylight-calendar-card | `custom:daylight-calendar-card` (file `skylight-calendar-card.js`) | v4.14.0 (v5.0.0 pending — major) | C | Calendar dashboard ×4. Renders no `ha-card`, so card_mod can't reach it. It is styled through its own `uix.style` option (CSS injected into its shadow root), with Carbon overrides built from v4.14.0 selectors. Re-check them after updating the card. `color_scheme: dark` forces a slate palette, which `--calendar-background` overrides. |
| TrashCard | `custom:trash-card` | 2.4.7 | A (Mushroom-based) | Home. |
| simple-timer-card | `custom:simple-timer-card` | v2.9.1 (2.9.2 pending) | C | Home (Alexa timers). |
| SpotifyPlus card | `custom:spotifyplus-card` | v1.0.77 | D | Entertainment popup. |
| tracking-number-card | `custom:tracking-number-card` | manual install (not HACS) | D | Deliveries. |
| Inter font (not a card) | `/local/fonts/inter.css?v=1` (`css` resource) | repo `www/fonts/`, added 2026-11-23 | n/a | Loads Inter for the Walnut theme's `--house-font`. Carbon uses Roboto and doesn't need it; it can be removed if Walnut is retired. Bump `?v=` when the file changes. |

## Target devices

Every design must work on all three. Same content everywhere, with the layout adapted per device.

| Device | Client | CSS viewport (W×H, measured by browser_mod) | Notes |
| --- | --- | --- | --- |
| Apolosign 15.6" wall tablet, **landscape** | HA Companion app (Android), dedicated non-admin user | **1715×965** | Kiosk: browser_mod keeps the sidebar collapsed (still expandable) and controls the sidebar items. Roles: ambient status, home control. Used by Jordan and guests: big touch targets, readable across the room. |
| Samsung Galaxy S24+ | HA Companion app, portrait | **384×798** | |
| 3840×2160 desktop, 150% scaling, maximised | Browser | **2372×1294** | Wide: watch `max_columns` and runaway stretching. |

Screenshot every change at these three exact sizes with `ha_get_dashboard_screenshot`
(`width`/`height`). Don't use its presets (390×844 / 768×1024 / 1280×800): they don't
match any of these devices. Icons that render blank in an engine capture should be
checked on a real device.
