"""Optional lightweight Python HTTP server & API wrapper for Kiroween Studio."""
import argparse
import json
import mimetypes
import tempfile
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from batch_export import export_batch_to_zip
from rendering import DEFAULT_LABELS, build_scene, render_svg
from scene import get_preset
from templates_data import (
    CANVAS_SIZE_PRESETS,
    PROP_PALETTE,
    QR_CARD_MODES,
    QUICK_START_TEMPLATES,
)
from themes import DEFAULT_DECORATIONS, DEFAULT_THEME, THEMES

ROOT_DIR = Path(__file__).resolve().parent


def build_api_catalog():
    """Return JSON-serializable templates, themes, size presets, and QR modes."""
    themes = [
        {
            "name": name,
            "tagline": cfg["tagline"],
            "accent": cfg["accent"],
            "glow": cfg["glow"],
            "shadow": cfg["shadow"],
            "plaque_bg": cfg["plaque_bg"],
        }
        for name, cfg in THEMES.items()
    ]
    return {
        "themes": themes,
        "templates": list(QUICK_START_TEMPLATES),
        "size_presets": list(CANVAS_SIZE_PRESETS),
        "qr_modes": list(QR_CARD_MODES),
        "props": list(PROP_PALETTE),
    }


def render_invitation_from_payload(payload):
    """Render an invitation SVG from an API JSON payload."""
    data = payload or {}
    theme_name = data.get("theme", DEFAULT_THEME)
    if theme_name not in THEMES:
        theme_name = DEFAULT_THEME
    preset = get_preset(data.get("preset", "Portrait Invitation"))
    values = {
        "Event Title": data.get("event_title", "KIROWEEN"),
        "Subtitle": data.get("subtitle", "A NIGHT OF HAUNTS & DELIGHTS"),
        "Date": data.get("date", "October 31, 2026"),
        "Time": data.get("time", "7:00 PM"),
        "Location": data.get("location", "The Old Manor"),
        "Guest Name": data.get("guest_name", "Honored Guest"),
        "Details": data.get("details", ""),
    }
    labels = dict(DEFAULT_LABELS)
    if data.get("qr_caption"):
        labels["qr_caption"] = str(data["qr_caption"])
    decorations = data.get("decorations") if isinstance(data.get("decorations"), dict) else DEFAULT_DECORATIONS
    qr_url = data.get("qr_url") if data.get("qr_enabled", True) else None
    scene = build_scene(
        values=values,
        theme_name=theme_name,
        decorations=decorations,
        qr_url=qr_url,
        preset=preset,
        animated=bool(data.get("animated", True)),
        labels=labels,
        title_family=data.get("title_font", "gothic"),
    )
    return render_svg(scene, include_zoom_script=False)


def build_batch_zip_bytes(csv_text, payload=None):
    """Generate a ZIP archive in memory containing personalized ?guest=Name invitations."""
    data = payload or {}
    theme_name = data.get("theme", DEFAULT_THEME)
    if theme_name not in THEMES:
        theme_name = DEFAULT_THEME
    base_values = {
        "Event Title": data.get("event_title", "KIROWEEN"),
        "Subtitle": data.get("subtitle", "A NIGHT OF HAUNTS & DELIGHTS"),
        "Date": data.get("date", "October 31, 2026"),
        "Time": data.get("time", "7:00 PM"),
        "Location": data.get("location", "The Old Manor"),
        "Guest Name": "Honored Guest",
        "Details": data.get("details", ""),
    }
    labels = dict(DEFAULT_LABELS)
    if data.get("qr_caption"):
        labels["qr_caption"] = str(data["qr_caption"])
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        csv_path = tmp_dir / "guests.csv"
        zip_path = tmp_dir / "kiroween-invitations.zip"
        csv_path.write_text(csv_text, encoding="utf-8")
        export_batch_to_zip(
            csv_path=csv_path,
            zip_path=zip_path,
            base_values=base_values,
            theme_name=theme_name,
            decorations=data.get("decorations") or DEFAULT_DECORATIONS,
            base_qr_url=data.get("qr_url", "https://kiroween.example.com/rsvp"),
            preset=data.get("preset", "Portrait Invitation"),
            animated=bool(data.get("animated", True)),
            labels=labels,
            title_family=data.get("title_font", "gothic"),
            include_png=bool(data.get("include_png", False)),
        )
        return zip_path.read_bytes()


class KiroweenHandler(BaseHTTPRequestHandler):
    """Serves the local Python API and static preview bundle when launched directly."""

    static_dir = ROOT_DIR / "dist"

    def log_message(self, format, *args):
        return

    def _send_bytes(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status, obj):
        self._send_bytes(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def _read_json(self):
        length = int(self.headers.get("Content-Length") or "0")
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self._send_json(HTTPStatus.OK, {"ok": True, "themes": len(THEMES), "templates": len(QUICK_START_TEMPLATES)})
        if path == "/api/catalog":
            return self._send_json(HTTPStatus.OK, build_api_catalog())

        base = self.static_dir if self.static_dir.is_dir() else ROOT_DIR / "public"
        target = (base / ("index.html" if path == "/" else path.lstrip("/"))).resolve()
        try:
            target.relative_to(base.resolve())
        except ValueError:
            return self._send_json(HTTPStatus.FORBIDDEN, {"error": "Forbidden"})
        if not target.is_file():
            return self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
        ctype, _ = mimetypes.guess_type(str(target))
        return self._send_bytes(HTTPStatus.OK, target.read_bytes(), ctype or "application/octet-stream")

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            payload = self._read_json()
        except Exception as exc:
            return self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"Invalid JSON payload: {exc}"})

        if path == "/api/render.svg":
            svg_xml = render_invitation_from_payload(payload)
            return self._send_bytes(HTTPStatus.OK, svg_xml.encode("utf-8"), "image/svg+xml; charset=utf-8")
        if path == "/api/batch-zip":
            csv_text = payload.get("csv", "")
            if not str(csv_text).strip():
                return self._send_json(HTTPStatus.BAD_REQUEST, {"error": "CSV text is required"})
            zip_bytes = build_batch_zip_bytes(csv_text, payload)
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Disposition", 'attachment; filename="kiroween-invitations.zip"')
            self.send_header("Content-Length", str(len(zip_bytes)))
            self.end_headers()
            self.wfile.write(zip_bytes)
            return
        return self._send_json(HTTPStatus.NOT_FOUND, {"error": "Unknown API endpoint"})


def run_server(host="127.0.0.1", port=8080):
    server = ThreadingHTTPServer((host, port), KiroweenHandler)
    print(f"Kiroween Studio Python server listening on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Kiroween Studio local Python API & static server.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    run_server(host=args.host, port=args.port)
