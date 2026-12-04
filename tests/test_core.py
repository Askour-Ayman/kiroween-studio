"""Regression tests for Kiroween Studio (root Python architecture)."""
import importlib.util
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from batch_export import (
    SAMPLE_CSV_CONTENT,
    append_guest_param,
    export_batch_to_zip,
    parse_guest_csv,
)
from qr import QR_MAX_BYTES, check_qr_capacity, generate_qr_matrix
from rendering import build_backdrop_scene, build_scene, render_png, render_svg
from scene import bake_scene_for_snapshot, get_preset, view_box
from server import build_api_catalog, build_batch_zip_bytes, render_invitation_from_payload
from templates_data import CANVAS_SIZE_PRESETS, QUICK_START_TEMPLATES, build_web_catalog, get_template
from themes import DEFAULT_DECORATIONS, THEMES


SAMPLE_VALUES = {
    "Event Title": "KIROWEEN",
    "Subtitle": "A NIGHT OF HAUNTS & DELIGHTS",
    "Date": "October 31, 2026",
    "Time": "7:00 PM",
    "Location": "The Old Manor, 13 Hollow Lane",
    "Guest Name": "Honored Guest",
    "Details": "Costumes Encouraged • Midnight Toast",
}


class TestQrEngine(unittest.TestCase):
    def test_qr_capacity_and_no_truncation(self):
        ok, length, mx = check_qr_capacity("https://kiroween.example.com/rsvp")
        self.assertTrue(ok)
        self.assertEqual(mx, QR_MAX_BYTES)
        self.assertGreater(length, 0)

        too_long = "https://example.com/" + "x" * 300
        fits, byte_len, _ = check_qr_capacity(too_long)
        self.assertFalse(fits)
        self.assertGreater(byte_len, QR_MAX_BYTES)
        self.assertIsNone(generate_qr_matrix(too_long))

    def test_qr_matrix_finder_pattern(self):
        matrix = generate_qr_matrix("https://kiroween.example.com/rsvp")
        self.assertIsNotNone(matrix)
        n = len(matrix)
        self.assertEqual(n, len(matrix[0]))
        self.assertTrue(all(matrix[0][:7]))
        self.assertTrue(all(matrix[6][:7]))


class TestThemesAndExports(unittest.TestCase):
    def test_phantom_masquerade_replaced_kid_theme(self):
        self.assertIn("Phantom Masquerade", THEMES)
        self.assertNotIn("Kid-Friendly Pumpkin Patch", THEMES)
        self.assertEqual(len(THEMES), 8)

    def test_all_themes_render_valid_xml_svg_and_backdrop(self):
        for theme_name in THEMES:
            with self.subTest(theme=theme_name):
                scene = build_scene(
                    values=SAMPLE_VALUES,
                    theme_name=theme_name,
                    decorations=DEFAULT_DECORATIONS,
                    qr_url="https://kiroween.example.com/rsvp?guest=honored-guest",
                    animated=True,
                )
                svg = render_svg(scene)
                root = ET.fromstring(svg)
                self.assertEqual(root.attrib.get("width"), "800")
                self.assertEqual(root.attrib.get("height"), "1120")
                self.assertIn("SCAN TO RSVP", svg)

                backdrop = build_backdrop_scene(theme_name=theme_name, decorations={}, animated=True)
                backdrop_svg = render_svg(backdrop, include_zoom_script=False, embed_fonts_import=False)
                ET.fromstring(backdrop_svg)

    def test_frankenstein_snapshot_preserves_peak_lightning(self):
        scene = build_scene(
            values=SAMPLE_VALUES,
            theme_name="Frankenstein Lab",
            decorations=DEFAULT_DECORATIONS,
            animated=True,
        )
        snapshot = bake_scene_for_snapshot(scene, capture_time_sec=0.0, ensure_peak_flash=True)
        flash_groups = [
            node for node in snapshot.nodes
            if node.get("k") == "g" and any(k.get("k") == "line" and k.get("stroke") == "#FFFFFF" for k in node.get("kids", []))
        ]
        self.assertGreaterEqual(len(flash_groups), 1)
        self.assertGreaterEqual(flash_groups[0]["op"], 0.85)

    def test_default_guest_has_no_personal_name(self):
        ui_src = (ROOT / "ui.py").read_text(encoding="utf-8")
        self.assertNotIn("Aymane", ui_src)

    def test_templates_size_presets_and_server_helpers(self):
        self.assertEqual(len(QUICK_START_TEMPLATES), 4)
        self.assertEqual(len(CANVAS_SIZE_PRESETS), 4)
        tpl = get_template("vampire-masquerade")
        self.assertEqual(tpl["theme"], "Phantom Masquerade")

        landscape = get_preset("Landscape Pass")
        vx0, vy0, vw, vh = view_box(landscape)
        self.assertLess(vx0, 0)
        self.assertGreater(vw, 1200)

        catalog = build_api_catalog()
        self.assertEqual(len(catalog["themes"]), 8)
        svg = render_invitation_from_payload({"theme": "Midnight Moon", "preset": "Landscape Pass", "guest_name": "Evelyn Vance"})
        root = ET.fromstring(svg)
        self.assertEqual(root.attrib.get("width"), "1200")
        self.assertEqual(root.attrib.get("height"), "675")

        zip_bytes = build_batch_zip_bytes(SAMPLE_CSV_CONTENT, {"theme": "Witch's Brew"})
        self.assertTrue(zip_bytes.startswith(b"PK"))
        disk_catalog = json.loads((ROOT / "public" / "scenes" / "catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(disk_catalog, build_web_catalog())

    @unittest.skipUnless(importlib.util.find_spec("PIL") is not None, "Pillow not installed")
    def test_png_raster_export(self):
        scene = build_scene(
            values=SAMPLE_VALUES,
            theme_name="Frankenstein Lab",
            decorations=DEFAULT_DECORATIONS,
            qr_url="https://kiroween.example.com/rsvp",
            animated=True,
        )
        png_bytes = render_png(scene, supersample=1, capture_time_sec=2.4, ensure_peak_flash=True)
        self.assertTrue(png_bytes.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertGreater(len(png_bytes), 5000)


class TestBatchExport(unittest.TestCase):
    def test_append_guest_param_and_csv_parsing(self):
        url = append_guest_param("https://kiroween.example.com/rsvp?ref=vip", "Evelyn Vance")
        self.assertIn("ref=vip", url)
        self.assertIn("guest=evelyn-vance", url)

        rows = parse_guest_csv(SAMPLE_CSV_CONTENT, base_values=SAMPLE_VALUES)
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0][0], "Evelyn Vance")
        self.assertEqual(rows[0][2]["table"], "Table 1")

    def test_export_batch_to_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            csv_path = tmp_dir / "guests.csv"
            zip_path = tmp_dir / "invitations.zip"
            csv_path.write_text(SAMPLE_CSV_CONTENT, encoding="utf-8")

            summary = export_batch_to_zip(
                csv_path,
                zip_path,
                base_values=SAMPLE_VALUES,
                theme_name="Phantom Masquerade",
                base_qr_url="https://kiroween.example.com/rsvp",
                include_png=False,
            )
            self.assertEqual(summary.total, 4)
            self.assertEqual(summary.svg_count, 4)
            self.assertTrue(zip_path.is_file())

            with zipfile.ZipFile(zip_path, "r") as zf:
                names = set(zf.namelist())
                self.assertIn("svg/001_evelyn-vance.svg", names)
                self.assertIn("manifest.json", names)
                manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
                self.assertEqual(manifest["theme"], "Phantom Masquerade")
                self.assertEqual(manifest["guests"][0]["qr_url"], "https://kiroween.example.com/rsvp?guest=evelyn-vance")


if __name__ == "__main__":
    unittest.main()
