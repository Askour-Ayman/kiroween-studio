# Kiroween Studio

**Kiroween Studio** is a **Python-first** desktop invitation studio and vector rendering engine for designing, animating, and batch-exporting Halloween party invitations—paired with a lightweight live web preview.

Built around a shared `600×800` coordinate scene graph in pure Python, every invitation renders identically across the interactive Tkinter desktop studio, animated standalone `.svg` exports, high-resolution Pillow `.png` snapshots, and automated CSV-to-ZIP guest batches.

---

## Core Python Architecture

| Module | Role |
| :--- | :--- |
| `main.py` | Launches the desktop Tkinter application |
| `ui.py` | Interactive desktop studio UI (live canvas, prop dragging, label/RSVP tabs, exports) |
| `themes.py` | 8 handcrafted atmospheric themes, palettes, ridges, and bespoke vector scenery |
| `sprites.py` | Parametric mascots, haunted oak trees, pumpkins, bats, candelabras, and props |
| `scene.py` | Pure `600×800` scene graph, SMIL animation builders, and `bake_scene_for_snapshot()` |
| `rendering.py` | Dual backend: CDATA-safe animated XML SVG + Pillow supersampled PNG renderer |
| `qr.py` | Dependency-free ISO/IEC 18004 Byte-mode QR encoder (ECC-L, versions 1–10, up to 271 bytes) |
| `templates_data.py` | Quick-start templates, canvas size presets, prop palette, and QR badge modes |
| `batch_export.py` | CLI & UI batch CSV-to-ZIP generator with per-guest `?guest=<Name>` QR tracking links |
| `server.py` | Optional zero-dependency local HTTP API & static preview server |
| `tests/test_core.py` | Headless unit test suite (`unittest`) covering scenes, QR encoding, snapshots, and ZIP export |

---

## Quick Start (Python Desktop & CLI)

### 1. Install Dependencies

Requires **Python 3.10+** (with standard-library `tkinter` for the desktop GUI) and `Pillow` for PNG rasterization:

```bash
pip install -r requirements.txt
```

### 2. Launch the Desktop Studio

```bash
python main.py
```

### 3. Batch-Generate Guest Invitations (CSV → ZIP)

Generate personalized `.svg` (and `.png` when Pillow is installed) invitations for an entire guest list, automatically appending `?guest=<slug>` to each scannable RSVP QR link:

```bash
python batch_export.py --csv guests.csv --output kiroween-invites.zip \
  --theme "Phantom Masquerade" \
  --qr-url "https://rsvp.example.com/kiroween"
```

Pass `--sample-csv` to export a starter CSV template, or use the **Labels & Batch** tab inside `python main.py`.

### 4. Run Python Unit Tests

```bash
python -m unittest discover -s tests -v
```

---

## 8 Handcrafted Atmospheric Themes

1. **Midnight Moon** — Haunted manor silhouette, swaying lantern, chimney smoke, and amber fireflies.
2. **Blood Moon** — Crimson eclipse, ruined gothic abbey, rose window glow, and wrought-iron gate.
3. **Harvest Night** — Rustic barn, turning wooden windmill blades, scarecrow, and harvest dusk.
4. **Witch's Brew** — Emerald forest clearing, glowing runes, moonlit cauldron, and drifting wisps.
5. **Frankenstein Lab** — Stormy spire, Tesla coils, and crackling high-voltage lightning bolts.
6. **Bone / Día de Muertos** — Marigold ofrenda candles, festive papel picado banners, and sugar skulls.
7. **Haunted Carnival** — Midnight striped big-top tent, string lights, and slowly turning Ferris wheel.
8. **Phantom Masquerade** — Gilded cathedral ballroom, crystal chandelier, crimson velvet drapes, and marble floor.

---

## Scannable QR & RSVP Tracking

**RSVP** (*Répondez s'il vous plaît*) lets guests confirm attendance directly from their phone. Every QR badge is encoded via the dependency-free `qr.py` module and can serve as:

- **Online RSVP Form** (`SCAN TO RSVP`) — Opens your party confirmation link.
- **Personal Door Pass** (`GUEST PASS`) — Appends `?guest=Name` in batch exports for individualized check-in links.
- **Venue Directions** (`VENUE MAP`) or **Schedule** (`PARTY LINEUP`).

---

## Peak-Effect Snapshots & XML-Safe SVG Exports

- **SVG Validity**: All `<style>` CSS font imports and embedded `@font-face` rules are wrapped inside XML `<![CDATA[...]]>` blocks so standalone `.svg` exports open cleanly without XML entity errors.
- **Frozen Active Effects in PNG**: `bake_scene_for_snapshot()` evaluates SMIL animations at peak visibility (e.g., bright window glow and full-intensity lightning bolts in *Frankenstein Lab*) before rasterizing so exported `.png` images never capture blank or mid-fade frames.

---

## Lightweight Web Preview Wrapper

A compact React + TypeScript + Vite preview (`src/`) is included so the project runs as an instant live web demo (`npm install && npm run build`) backed by vector backdrops exported from Python (`public/scenes/*.svg`):

```bash
npm install
npm run dev     # Live web preview on http://localhost:3000
npm run build   # Production bundle in dist/
```

---

## How Kiro Was Used

- **Spec-Driven Refactoring**: Organized the dual rendering pipeline (`scene.py` + `rendering.py`) around a single immutable `600×800` coordinate contract so preview, SVG, and PNG exports stay pixel-aligned.
- **Modular Scene & Sprite Composition**: Separated parametric vector art (`sprites.py`) from theme palettes and scenery (`themes.py`), upgrading early themes and replacing placeholder scenes with bespoke architecture like *Phantom Masquerade*.
- **Automated Headless QA**: Built `tests/test_core.py` to validate XML well-formedness across all 8 themes, verify peak lightning state preservation during snapshot baking, enforce ISO/IEC 18004 QR capacity limits, and test CSV-to-ZIP `?guest=` batch output.
written by askour and akdim
