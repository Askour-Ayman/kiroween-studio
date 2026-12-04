# Kiroween Studio — Python-First Architecture

## Overview

Kiroween Studio is a **Python-first** Halloween invitation design system. All rendering logic lives in pure Python. The React/Vite web layer is a thin preview wrapper that consumes SVG exports produced by the Python pipeline.

The canonical card coordinate space is **600 × 800 px** (portrait). Every output — Tkinter canvas, animated SVG, supersampled PNG, and batch ZIP — is derived from the same scene graph.

---

## Module Map

| Module | Responsibility |
|:---|:---|
| `main.py` | Entry point — imports `ui.launch()` and calls it under `__main__` guard |
| `ui.py` | Tkinter desktop studio: live canvas, prop dragging, four-tab sidebar (Content / QR & RSVP / Decorations / Labels & Batch), undo/redo stack, export buttons |
| `themes.py` | 8 handcrafted atmospheric themes: palettes, sky gradient stops, ridge polylines, and bespoke procedural scenery builders |
| `sprites.py` | Parametric vector mascots and props: haunted oak trees, jack-o'-lanterns, bats, candelabras, spiders, skeletons, Ferris wheel, carnival tent, and all `DECOR_KINDS` |
| `scene.py` | Immutable `600 × 800` scene graph, SMIL animation helpers (`a_sway`, `a_float`, `a_flash`, `a_flicker`, `a_spin`, `a_twinkle`), `bake_scene_for_snapshot()`, canvas presets |
| `rendering.py` | Dual-backend renderer: CDATA-safe animated XML SVG writer and Pillow-based supersampled PNG rasterizer; `build_scene()`, `build_backdrop_scene()`, `render_svg()`, `render_png()` |
| `qr.py` | Dependency-free ISO/IEC 18004 QR encoder — Byte mode, ECC-L, versions 1–10, up to 271 UTF-8 bytes, zero third-party imports |
| `batch_export.py` | CLI and UI batch generator: reads guest CSV, appends `?guest=<slug>` to each QR URL, produces per-guest SVG + PNG, bundles into a ZIP archive with `manifest.json` |
| `templates_data.py` | Quick-start templates, canvas size presets, prop palette catalogue, QR badge modes, `build_web_catalog()` for the React frontend |
| `server.py` | Optional zero-dependency HTTP API and static file server for local web preview (`python server.py`) |
| `tests/test_core.py` | Headless `unittest` suite: XML well-formedness across all 8 themes, peak lightning preservation, ISO/IEC 18004 QR capacity, CSV-to-ZIP guest slug output |

---

## 8 Animated Halloween Themes

Each theme is defined in `themes.py` as a dictionary entry in `THEMES` with keys: `palette`, `sky`, `ridges`, `scenery_fn`, and `tagline`.

1. **Midnight Moon** — Victorian manor silhouette, swaying lantern, chimney smoke rings, amber fireflies
2. **Blood Moon** — Crimson eclipse, ruined gothic abbey, rose window glow, wrought-iron gate
3. **Harvest Night** — Rustic barn, rotating wooden windmill blades, scarecrow, harvest-dusk gradient
4. **Witch's Brew** — Emerald forest clearing, glowing runes, moonlit cauldron, drifting wisps
5. **Frankenstein Lab** — Gothic spire, Tesla coils, crackling high-voltage lightning bolts (active/peak PNG bake)
6. **Día de Muertos** — Marigold ofrenda candles, festive papel picado banners, sugar skull motifs
7. **Haunted Carnival** — Striped big-top tent, string lights, slowly rotating Ferris wheel
8. **Phantom Masquerade** — Gilded cathedral ballroom, crystal chandelier, crimson velvet drapes, marble floor

---

## SVG and PNG Export Rules

### CDATA-safe XML SVG
All `<style>` blocks containing CSS `@font-face` declarations and Google Fonts `@import` rules are wrapped in `<![CDATA[...]]>` so standalone `.svg` files open without XML entity parse errors.

### Base64 font embedding
When a web font is unavailable at export time, `rendering.py` falls back to base64-encoding the font binary directly into the `@font-face` `src:` data URI, keeping the SVG self-contained and portable.

### Peak-effect PNG snapshots
`scene.py:bake_scene_for_snapshot()` evaluates every SMIL animation at the moment of maximum visual intensity before passing the scene to the PNG rasterizer. This ensures exported `.png` files capture bright glows (e.g., full-intensity lightning in *Frankenstein Lab*, peak chandelier sparkle in *Phantom Masquerade*) rather than blank or mid-fade frames.

### Active lightning PNG/SVG
The *Frankenstein Lab* theme generates both `lightning-peak.png` (snapshot at `t=0` with bolts at full opacity) and `lightning-active.svg` (animated SMIL version with looping flash).

---

## QR Code Engine (`qr.py`)

- Standard: **ISO/IEC 18004** Byte mode, error-correction level **L**
- Versions: **1–10** (21×21 to 57×57 modules)
- Capacity: up to **271 UTF-8 bytes**
- Dependencies: **none** — pure Python standard library only
- Offline: works with no network access; all QR badges render identically in Tkinter preview, SVG, PNG, and batch ZIP

---

## CSV-to-ZIP Batch Generation (`batch_export.py`)

```
python batch_export.py \
  --csv guests.csv \
  --output kiroween-invites.zip \
  --theme "Phantom Masquerade" \
  --qr-url "https://rsvp.example.com/kiroween"
```

Each row in `guests.csv` (columns: `guest`, `table`, `plus_one`, `dress_code`) produces:
- `<slug>.svg` — animated invitation with `?guest=<slug>` appended to the QR URL
- `<slug>.png` — rasterized snapshot (when Pillow is available)

The ZIP root also contains `manifest.json` listing every guest, their slug, and the QR URL used.

---

## Web Preview Layer (`src/`)

React + TypeScript + Vite. Consumes `public/scenes/*.svg` (exported from Python) and `public/scenes/catalog.json` (generated by `templates_data.build_web_catalog()`). The web layer has no rendering logic of its own; it is a live iframe-style viewer backed entirely by Python-produced assets.

```
npm install
npm run dev    # http://localhost:5173
npm run build  # production bundle → dist/
```
