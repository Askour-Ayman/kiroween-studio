"""Batch CSV-to-ZIP & directory exporter for Kiroween Studio.

Reads a guest list CSV file, builds personalized SVG + PNG invitations per
guest with ``?guest=<slug>`` RSVP QR tracking links, and packages everything
(plus a ``manifest.json`` summary) into a compressed ZIP archive or folder.
"""
import argparse
import csv
import io
import json
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Iterable, List, Optional
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from qr import check_qr_capacity
from rendering import DEFAULT_LABELS, build_scene, render_png, render_svg
from scene import DEFAULT_PRESET, get_preset, slugify
from themes import DEFAULT_DECORATIONS, DEFAULT_THEME

SAMPLE_CSV_CONTENT = """guest,table,plus_one,dress_code
Evelyn Vance,Table 1,+1 Guest,Victorian Gothic
Julian Thorne,Table 2,Plus-One Welcome,Phantom Black & Gold
Celeste Moreau,Table 3,,Crimson Velvet
Marcus Blackwood,Table 4,+1 Guest,Midnight Formal
"""


@dataclass
class BatchItemResult:
    index: int
    guest: str
    slug: str
    qr_url: Optional[str]
    qr_included: bool
    svg_filename: str
    png_filename: Optional[str]


@dataclass
class BatchExportSummary:
    total: int
    svg_count: int
    png_count: int
    skipped_qr: int
    png_available: bool
    output_path: str
    items: List[BatchItemResult]


def append_guest_param(url: str, guest_name: str) -> str:
    """Append or replace ``?guest=<slug>`` while preserving existing params."""
    cleaned = (url or "").strip()
    if not cleaned:
        return ""
    parsed = urlparse(cleaned)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query["guest"] = slugify(guest_name)
    return urlunparse(parsed._replace(query=urlencode(query)))


def parse_guest_csv(csv_text: str, base_values: Optional[dict] = None,
                    base_extras: Optional[dict] = None) -> List[tuple]:
    """Parse bilingual CSV rows into ``(guest_name, values_dict, extras_dict)``."""
    base_vals = dict(base_values or {})
    base_ext = dict(base_extras or {})
    rows = []
    reader = csv.DictReader(io.StringIO(csv_text.lstrip("\ufeff")))
    for idx, row in enumerate(reader, 1):
        norm = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
        guest = (
            norm.get("guest")
            or norm.get("guest name")
            or norm.get("guest_name")
            or norm.get("nom")
            or norm.get("invité")
            or norm.get("invite")
            or norm.get("name")
            or f"Guest {idx}"
        )
        vals = dict(base_vals)
        vals["Guest Name"] = guest
        for field_key, col_names in (
            ("Event Title", ("event title", "title", "titre")),
            ("Subtitle", ("subtitle", "sous-titre")),
            ("Date", ("date",)),
            ("Time", ("time", "heure")),
            ("Location", ("location", "lieu", "venue")),
            ("Details", ("details", "notes")),
        ):
            for col in col_names:
                if norm.get(col):
                    vals[field_key] = norm[col]
                    break

        extras = dict(base_ext)
        if norm.get("table"):
            extras["table"] = norm["table"]
        plus_val = norm.get("plus_one") or norm.get("plus one") or norm.get("plus-one")
        if plus_val:
            extras["plus_one"] = plus_val
        dress_val = norm.get("dress_code") or norm.get("dress code")
        if dress_val:
            extras["dress_code"] = dress_val

        rows.append((guest, vals, extras))
    return rows


def _can_render_png() -> bool:
    try:
        import PIL  # noqa: F401
        return True
    except ImportError:
        return False


def _prepare_guest_assets(
    idx: int,
    guest: str,
    vals: dict,
    extras: dict,
    *,
    theme_name: str,
    decorations: dict,
    base_qr_url: Optional[str],
    preset,
    animated: bool,
    labels: dict,
    title_family: str,
    include_png: bool,
    capture_time_sec: float,
):
    guest_qr = append_guest_param(base_qr_url, guest) if base_qr_url else None
    qr_skipped = False
    if guest_qr:
        fits, _, _ = check_qr_capacity(guest_qr)
        if not fits:
            guest_qr = None
            qr_skipped = True

    svg_scene = build_scene(
        values=vals,
        theme_name=theme_name,
        decorations=decorations,
        qr_url=guest_qr,
        preset=preset,
        animated=animated,
        extras=extras,
        labels=labels,
        title_family=title_family,
    )
    svg_bytes = render_svg(svg_scene).encode("utf-8")

    png_bytes = None
    if include_png:
        png_scene = build_scene(
            values=vals,
            theme_name=theme_name,
            decorations=decorations,
            qr_url=guest_qr,
            preset=preset,
            animated=True,
            extras=extras,
            labels=labels,
            title_family=title_family,
        )
        png_bytes = render_png(png_scene, capture_time_sec=capture_time_sec, ensure_peak_flash=True)

    slug = f"{idx:03d}_{slugify(guest)}"
    return slug, guest_qr, qr_skipped, svg_bytes, png_bytes


def export_batch_to_zip(
    csv_path,
    zip_path,
    *,
    base_values: Optional[dict] = None,
    base_extras: Optional[dict] = None,
    labels: Optional[dict] = None,
    theme_name: str = DEFAULT_THEME,
    preset=None,
    title_family: str = "gothic",
    base_qr_url: Optional[str] = "https://kiroween.example.com/rsvp",
    animated: bool = True,
    decorations: Optional[dict] = None,
    include_png: bool = True,
    capture_time_sec: float = 2.4,
    progress_cb: Optional[Callable[[int, int, str], None]] = None,
) -> BatchExportSummary:
    """Generate SVG (+ optional PNG) invitations from CSV and bundle into a ZIP."""
    csv_text = Path(csv_path).read_text(encoding="utf-8-sig")
    parsed = parse_guest_csv(csv_text, base_values=base_values, base_extras=base_extras)
    preset_obj = preset if hasattr(preset, "px") else get_preset(preset or DEFAULT_PRESET.name)
    decos = decorations if decorations is not None else DEFAULT_DECORATIONS
    lbls = dict(DEFAULT_LABELS)
    if labels:
        lbls.update(labels)

    png_ready = include_png and _can_render_png()
    out_zip = Path(zip_path)
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    items: List[BatchItemResult] = []
    svg_count = 0
    png_count = 0
    skipped_qr = 0

    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        total = len(parsed)
        for idx, (guest, vals, extras) in enumerate(parsed, 1):
            slug, guest_qr, qr_skipped, svg_bytes, png_bytes = _prepare_guest_assets(
                idx,
                guest,
                vals,
                extras,
                theme_name=theme_name,
                decorations=decos,
                base_qr_url=base_qr_url,
                preset=preset_obj,
                animated=animated,
                labels=lbls,
                title_family=title_family,
                include_png=png_ready,
                capture_time_sec=capture_time_sec,
            )
            if qr_skipped:
                skipped_qr += 1

            svg_name = f"svg/{slug}.svg"
            zf.writestr(svg_name, svg_bytes)
            svg_count += 1

            png_name = None
            if png_bytes is not None:
                png_name = f"png/{slug}.png"
                zf.writestr(png_name, png_bytes)
                png_count += 1

            items.append(
                BatchItemResult(
                    index=idx,
                    guest=guest,
                    slug=slug,
                    qr_url=guest_qr,
                    qr_included=guest_qr is not None,
                    svg_filename=svg_name,
                    png_filename=png_name,
                )
            )
            if progress_cb:
                progress_cb(idx, total, guest)

        manifest = {
            "theme": theme_name,
            "preset": preset_obj.name,
            "total": len(items),
            "svg_count": svg_count,
            "png_count": png_count,
            "skipped_qr": skipped_qr,
            "guests": [asdict(item) for item in items],
        }
        zf.writestr("manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False))

    return BatchExportSummary(
        total=len(items),
        svg_count=svg_count,
        png_count=png_count,
        skipped_qr=skipped_qr,
        png_available=png_ready,
        output_path=str(out_zip),
        items=items,
    )


def export_batch_to_directory(
    csv_path,
    out_dir,
    *,
    base_values: Optional[dict] = None,
    base_extras: Optional[dict] = None,
    labels: Optional[dict] = None,
    theme_name: str = DEFAULT_THEME,
    preset=None,
    title_family: str = "gothic",
    base_qr_url: Optional[str] = "https://kiroween.example.com/rsvp",
    animated: bool = True,
    decorations: Optional[dict] = None,
    include_png: bool = True,
    capture_time_sec: float = 2.4,
    progress_cb: Optional[Callable[[int, int, str], None]] = None,
) -> BatchExportSummary:
    """Generate personalized SVG (+ optional PNG) invitations directly into a folder."""
    csv_text = Path(csv_path).read_text(encoding="utf-8-sig")
    parsed = parse_guest_csv(csv_text, base_values=base_values, base_extras=base_extras)
    preset_obj = preset if hasattr(preset, "px") else get_preset(preset or DEFAULT_PRESET.name)
    decos = decorations if decorations is not None else DEFAULT_DECORATIONS
    lbls = dict(DEFAULT_LABELS)
    if labels:
        lbls.update(labels)

    png_ready = include_png and _can_render_png()
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    items: List[BatchItemResult] = []
    svg_count = 0
    png_count = 0
    skipped_qr = 0

    total = len(parsed)
    for idx, (guest, vals, extras) in enumerate(parsed, 1):
        slug, guest_qr, qr_skipped, svg_bytes, png_bytes = _prepare_guest_assets(
            idx,
            guest,
            vals,
            extras,
            theme_name=theme_name,
            decorations=decos,
            base_qr_url=base_qr_url,
            preset=preset_obj,
            animated=animated,
            labels=lbls,
            title_family=title_family,
            include_png=png_ready,
            capture_time_sec=capture_time_sec,
        )
        if qr_skipped:
            skipped_qr += 1

        svg_name = f"{slug}.svg"
        (out_path / svg_name).write_bytes(svg_bytes)
        svg_count += 1

        png_name = None
        if png_bytes is not None:
            png_name = f"{slug}.png"
            (out_path / png_name).write_bytes(png_bytes)
            png_count += 1

        items.append(
            BatchItemResult(
                index=idx,
                guest=guest,
                slug=slug,
                qr_url=guest_qr,
                qr_included=guest_qr is not None,
                svg_filename=svg_name,
                png_filename=png_name,
            )
        )
        if progress_cb:
            progress_cb(idx, total, guest)

    return BatchExportSummary(
        total=len(items),
        svg_count=svg_count,
        png_count=png_count,
        skipped_qr=skipped_qr,
        png_available=png_ready,
        output_path=str(out_path),
        items=items,
    )


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Kiroween batch CSV-to-ZIP invitation generator")
    parser.add_argument("csv_file", help="Path to guest list CSV file")
    parser.add_argument("--zip", dest="zip_path", default="kiroween_invitations.zip",
                        help="Output ZIP archive path (default: kiroween_invitations.zip)")
    parser.add_argument("--theme", default=DEFAULT_THEME, help="Theme name")
    parser.add_argument("--qr-url", default="https://kiroween.example.com/rsvp",
                        help="Base RSVP URL (appends ?guest=<slug> per guest)")
    parser.add_argument("--no-png", action="store_true", help="Skip Pillow PNG rendering")
    args = parser.parse_args(list(argv) if argv is not None else None)

    summary = export_batch_to_zip(
        args.csv_file,
        args.zip_path,
        theme_name=args.theme,
        base_qr_url=args.qr_url,
        include_png=not args.no_png,
    )
    print(
        f"Exported {summary.svg_count} SVGs and {summary.png_count} PNGs "
        f"to {summary.output_path} (skipped QR: {summary.skipped_qr})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
