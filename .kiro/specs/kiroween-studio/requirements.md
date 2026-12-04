# Kiroween Studio — Functional Requirements

## Project Identity

- **Name**: Kiroween Studio
- **Category**: Kiroween 2026 Hackathon — Costume Contest
- **Stack**: Python 3.10+ (primary), React + TypeScript + Vite (web preview wrapper)
- **Dependencies**: `Pillow` for PNG rasterization; everything else is Python standard library

---

## FR-01 — Desktop Invitation Studio

| ID | Requirement |
|:---|:---|
| FR-01-1 | The app shall launch via `python main.py` on any system with Python 3.10+ and `tkinter` |
| FR-01-2 | The Tkinter canvas shall re-render the full scene on every field edit, theme change, decoration move, or toggle, with no manual refresh needed |
| FR-01-3 | The studio shall provide live animated preview (SMIL animations simulated via `eval_anim`) with a **Live Motion** toggle |
| FR-01-4 | The user shall be able to undo and redo decoration changes via dedicated buttons (40-step stack) |
| FR-01-5 | The user shall be able to drag decorations on the canvas and resize them via scroll wheel or Scale ±  buttons |

## FR-02 — Themes

| ID | Requirement |
|:---|:---|
| FR-02-1 | The app shall ship exactly **8 atmospheric themes** selectable from a dropdown |
| FR-02-2 | Each theme shall define a sky gradient, ridge polylines, bespoke scenery geometry, and at least one SMIL animation |
| FR-02-3 | The *Frankenstein Lab* theme shall include crackling lightning bolts that animate with `a_flash` |
| FR-02-4 | The *Phantom Masquerade* theme shall include a gilded ballroom with chandelier, crimson drapes, and marble floor |
| FR-02-5 | Switching themes shall update the canvas and the tagline in the top bar without resetting field content |

## FR-03 — QR Code & RSVP

| ID | Requirement |
|:---|:---|
| FR-03-1 | QR badges shall be generated offline by `qr.py` with no third-party dependencies |
| FR-03-2 | The encoder shall implement ISO/IEC 18004 Byte mode, ECC-L, versions 1–10 |
| FR-03-3 | Payloads exceeding `QR_MAX_BYTES` (271 bytes) shall be rejected with a user-visible warning and the QR badge auto-disabled |
| FR-03-4 | The UI shall offer at least 4 QR badge caption presets: SCAN TO RSVP, GUEST PASS, VENUE MAP, PARTY LINEUP |
| FR-03-5 | A notice shall appear when the QR URL contains `example.com`, prompting the user to replace it |

## FR-04 — Rendering & Export

| ID | Requirement |
|:---|:---|
| FR-04-1 | SVG exports shall be valid standalone XML — all `<style>` font rules inside `<![CDATA[...]]>` |
| FR-04-2 | PNG exports shall use `bake_scene_for_snapshot()` to freeze animations at peak visibility before rasterizing |
| FR-04-3 | *Frankenstein Lab* active lightning shall be captured at full bolt opacity in both PNG and peak-SVG exports |
| FR-04-4 | The studio shall export fonts as base64 data URIs when the web font binary is available locally |
| FR-04-5 | Both SVG and PNG export dialogs shall suggest a sensible default filename derived from theme and event title |

## FR-05 — Batch CSV-to-ZIP

| ID | Requirement |
|:---|:---|
| FR-05-1 | `batch_export.py` shall accept `--csv`, `--output`, `--theme`, and `--qr-url` arguments |
| FR-05-2 | Each guest row shall produce a personalized SVG with `?guest=<slug>` appended to the QR URL |
| FR-05-3 | PNG variants shall be included in the ZIP when Pillow is installed |
| FR-05-4 | A `manifest.json` shall be written at the ZIP root listing every guest, their slug, and their QR URL |
| FR-05-5 | `--sample-csv` flag shall export a CSV template without processing any guests |

## FR-06 — Web Preview

| ID | Requirement |
|:---|:---|
| FR-06-1 | `npm install && npm run build` shall produce a working `dist/` bundle with no errors |
| FR-06-2 | The web UI shall load scene SVGs from `public/scenes/*.svg` and the catalog from `public/scenes/catalog.json` |
| FR-06-3 | The web layer shall contain no independent rendering logic — all visual assets come from the Python pipeline |

## FR-07 — Test Coverage

| ID | Requirement |
|:---|:---|
| FR-07-1 | `python -m unittest discover -s tests -v` shall pass with 0 failures and 0 errors |
| FR-07-2 | Tests shall validate XML well-formedness for all 8 theme SVG outputs |
| FR-07-3 | Tests shall verify that `bake_scene_for_snapshot()` preserves peak lightning state |
| FR-07-4 | Tests shall verify ISO/IEC 18004 QR capacity limits (accept under limit, reject over) |
| FR-07-5 | Tests shall verify that batch ZIP output contains `?guest=<slug>` in each personalized QR URL |
