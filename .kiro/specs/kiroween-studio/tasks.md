# Kiroween Studio — Completed Verification Tasks

All tasks below have been implemented and verified as of the Kiroween 2026 Hackathon submission.

## Phase 1 — Core Python Engine

- [x] **T-01** Establish `600 × 800` coordinate contract across all outputs (`scene.py:CARD_W`, `CARD_H`)
- [x] **T-02** Implement dual-backend renderer: animated CDATA-safe SVG and Pillow PNG (`rendering.py`)
- [x] **T-03** Implement `bake_scene_for_snapshot()` to freeze animations at peak intensity before PNG rasterization
- [x] **T-04** Implement dependency-free ISO/IEC 18004 QR encoder, Byte mode, ECC-L, versions 1–10 (`qr.py`)
- [x] **T-05** Implement CSV-to-ZIP batch generator with `?guest=<slug>` QR personalization (`batch_export.py`)
- [x] **T-06** Build base64 font embedding for self-contained SVG exports (`rendering.py`)

## Phase 2 — Themes & Sprites

- [x] **T-07** Implement all 8 atmospheric themes in `themes.py` with unique scenery, palette, and animation
- [x] **T-08** Implement *Midnight Moon*: manor silhouette, swaying lantern, chimney smoke, fireflies
- [x] **T-09** Implement *Blood Moon*: crimson eclipse, ruined abbey, rose window, wrought-iron gate
- [x] **T-10** Implement *Harvest Night*: barn, rotating windmill, scarecrow, harvest gradient
- [x] **T-11** Implement *Witch's Brew*: forest clearing, cauldron, glowing runes, drifting wisps
- [x] **T-12** Implement *Frankenstein Lab*: Gothic spire, Tesla coils, `a_flash` lightning bolts
- [x] **T-13** Implement *Día de Muertos*: marigold candles, papel picado banners, sugar skulls
- [x] **T-14** Implement *Haunted Carnival*: striped big-top tent, string lights, `a_spin` Ferris wheel
- [x] **T-15** Implement *Phantom Masquerade*: gilded ballroom, crystal chandelier, crimson drapes, marble floor
- [x] **T-16** Build parametric sprite library (`sprites.py`): pumpkins, bats, oaks, candelabras, skeletons, spiders

## Phase 3 — Desktop Studio UI

- [x] **T-17** Build four-tab Tkinter sidebar: Content, QR & RSVP, Decorations, Labels & Batch
- [x] **T-18** Implement live canvas with SMIL animation simulation via `eval_anim()`
- [x] **T-19** Implement drag-to-move decorations on canvas with boundary clamping
- [x] **T-20** Implement scroll-wheel + Scale ± button decoration resizing
- [x] **T-21** Implement 40-step undo/redo stack for decoration changes
- [x] **T-22** Implement QR capacity guard with auto-disable and user-visible warning

## Phase 4 — Web Preview

- [x] **T-23** Build React + TypeScript + Vite theme gallery consuming `public/scenes/catalog.json`
- [x] **T-24** Export all 8 theme backdrop SVGs to `public/scenes/` and generate `catalog.json`
- [x] **T-25** Add peak-effect SVG variants (`*-peak.svg`) for Frankenstein Lab and Phantom Masquerade
- [x] **T-26** Confirm `npm run build` produces clean `dist/` bundle with no errors

## Phase 5 — QA & Hackathon Preparation

- [x] **T-27** Write `tests/test_core.py` with headless `unittest` suite
- [x] **T-28** Verify XML well-formedness of all 8 theme SVG exports (ET.fromstring)
- [x] **T-29** Verify `bake_scene_for_snapshot()` preserves peak lightning state
- [x] **T-30** Verify ISO/IEC 18004 QR capacity: short URL accepted, 300-byte URL rejected
- [x] **T-31** Verify batch ZIP produces `?guest=<slug>` in each personalized QR URL
- [x] **T-32** Remove AI Studio artifacts (`metadata.json`, AI Studio `vite.config.ts` comments)
- [x] **T-33** Create `.kiro/steering/design.md` documenting Python-first architecture
- [x] **T-34** Create `.kiro/specs/kiroween-studio/` requirements, design, and tasks docs
- [x] **T-35** Create `.kiro/hooks/run-tests.json` agent hook on `.py` file save
- [x] **T-36** Verify `.gitignore` tracks `.kiro/` and ignores `__pycache__/`, `.venv/`, `node_modules/`, `dist/`
- [x] **T-37** Confirm `README.md` covers Python app, web studio, and "How Kiro Was Used" section
