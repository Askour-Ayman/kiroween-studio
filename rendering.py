"""Scene composition and the two export backends (SVG and Pillow PNG)."""
import base64
import math
import random
import re
import xml.etree.ElementTree as ET
from io import BytesIO
from pathlib import Path

from qr import check_qr_capacity, generate_qr_matrix, qr_runs
from scene import (
    CARD_H,
    CARD_W,
    FONT_STACKS,
    Scene,
    a_color,
    a_twinkle,
    bake_scene_for_snapshot,
    blend_colors,
    fit_size,
    get_preset,
    hex_to_rgb,
)
import sprites
from themes import DEFAULT_DECORATIONS, DEFAULT_THEME, QR_BOX_BOUNDS, THEMES

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)

DEFAULT_LABELS = {
    "header": "YOU ARE CORDIALLY INVITED",
    "guest_prefix": "IN HONOR OF",
    "table_label": "TABLE",
    "plus_one_text": "PLUS-ONE WELCOME",
    "dress_label": "DRESS CODE",
    "qr_caption": "SCAN TO RSVP",
}

QR_PURPOSE_PRESETS = (
    ("SCAN TO RSVP", "Links guests straight to your online RSVP confirmation form."),
    ("GUEST PASS", "Acts as a personal door check-in ticket with ?guest= tracking."),
    ("VENUE MAP", "Opens directions or parking instructions for the party venue."),
    ("PARTY LINEUP", "Shows costume contest times, menu, and evening schedule."),
)

BASELINE_SHIFT = 0.35
FONT_DIR = Path(__file__).with_name("fonts")

EYEBROW_Y, TITLE_Y, SUBTITLE_Y = 64.0, 246.0, 292.0
BANNER = {"x1": 82.0, "y1": 310.0, "x2": 518.0, "y2": 398.0, "cx": 300.0}
STAR_SEEDS = (
    (75, 120), (156, 196), (305, 96), (553, 260), (360, 225), (48, 205), (108, 252),
    (195, 72), (243, 145), (278, 215), (332, 173), (390, 82), (520, 94), (572, 180),
    (87, 292), (215, 260), (385, 255), (133, 165), (320, 52), (555, 310),
)
MOON = (457.0, 150.0)

_GOOGLE_FONTS_IMPORT = (
    "@import url('https://fonts.googleapis.com/css2?"
    "family=Cinzel+Decorative:wght@700&"
    "family=Cinzel:wght@600;700&"
    "family=Creepster&"
    "family=Metal+Mania&"
    "family=Pirata+One&"
    "family=Plus+Jakarta+Sans:wght@500;600;700&"
    "family=UnifrakturMaguntia&display=swap');"
)

_SVG_ZOOM_SCRIPT = """
(function(){
  var svg = document.documentElement;
  var vb = svg.getAttribute('viewBox').split(' ').map(Number);
  var orig = vb.slice();
  var zoomed = false;
  function setVB(b){ svg.setAttribute('viewBox', b.map(function(n){ return n.toFixed(2); }).join(' ')); }
  svg.addEventListener('click', function(e){
    var pt = svg.createSVGPoint();
    pt.x = e.clientX; pt.y = e.clientY;
    var ctm = svg.getScreenCTM();
    var p = ctm ? pt.matrixTransform(ctm.inverse()) : {x: orig[0]+orig[2]/2, y: orig[1]+orig[3]/2};
    zoomed = !zoomed;
    if (!zoomed){ setVB(orig); svg.style.cursor = 'zoom-in'; return; }
    var z = 0.55;
    var nw = orig[2]*z, nh = orig[3]*z;
    var nx = Math.max(orig[0], Math.min(orig[0]+orig[2]-nw, p.x - nw/2));
    var ny = Math.max(orig[1], Math.min(orig[1]+orig[3]-nh, p.y - nh/2));
    setVB([nx, ny, nw, nh]);
    svg.style.cursor = 'zoom-out';
  });
  svg.addEventListener('wheel', function(e){
    e.preventDefault();
    var factor = e.deltaY ? (Math.abs(e.deltaY) / e.deltaY == 1 ? 1.12 : 0.88) : 1.0;
    var pt = svg.createSVGPoint();
    pt.x = e.clientX; pt.y = e.clientY;
    var ctm = svg.getScreenCTM();
    var p = ctm ? pt.matrixTransform(ctm.inverse()) : {x: vb[0]+vb[2]/2, y: vb[1]+vb[3]/2};
    var nw = Math.max(orig[2]*0.25, Math.min(orig[2], vb[2]*factor));
    var nh = Math.max(orig[3]*0.25, Math.min(orig[3], vb[3]*factor));
    var rx = (p.x - vb[0]) / vb[2], ry = (p.y - vb[1]) / vb[3];
    var nx = Math.max(orig[0], Math.min(orig[0]+orig[2]-nw, p.x - rx*nw));
    var ny = Math.max(orig[1], Math.min(orig[1]+orig[3]-nh, p.y - ry*nh));
    vb = [nx, ny, nw, nh];
    zoomed = nw != orig[2];
    svg.style.cursor = zoomed ? 'zoom-out' : 'zoom-in';
    setVB(vb);
  }, {passive: false});
})();
""".strip()


def plaque_box(qr_active):
    if qr_active:
        return {"x1": 36.0, "y1": 668.0, "x2": 474.0, "y2": 768.0, "cx": 255.0, "max_w": 408.0}
    return {"x1": 54.0, "y1": 668.0, "x2": 546.0, "y2": 768.0, "cx": 300.0, "max_w": 462.0}


def nudge_clear_of_qr(decorations):
    qx0, qy0, qx1, qy1 = QR_BOX_BOUNDS
    result = {}
    for name, deco in decorations.items():
        d = dict(deco)
        ex, ey = sprites.decoration_extents(d["kind"], float(d.get("scale", 1.0)))
        if d["x"] + ex > qx0 and d["x"] - ex < qx1 and d["y"] + ey > qy0 and d["y"] - ey < qy1:
            d["x"] = round(min(d["x"], qx0 - ex - 8.0), 1)
            d["y"] = round(min(d["y"], qy0 - ey - 8.0), 1)
        result[name] = d
    return result


def qr_for(url):
    fits, _, _ = check_qr_capacity(url)
    return generate_qr_matrix(url) if fits else None


def _sky(b):
    th = b.theme
    b.grad(b.vx0, b.vy0, b.vw, b.vh, th["top"], th["bottom"])
    mx, my = MOON
    style = th.get("moon_style", "plain")
    if style == "marigold":
        for k in range(16):
            a = math.radians(k * 22.5)
            b.ell(mx + 52 * math.cos(a), my + 52 * math.sin(a), 13, 6.5, "#FFB000", op=0.9)
    elif style == "filigree":
        b.ell(mx, my, 52, 52, None, th["accent"], 1.2, op=0.48)
        b.ell(mx, my, 58, 58, None, th["accent"], 0.7, op=0.28)
        for k in range(8):
            a = math.radians(k * 45)
            b.ell(mx + 55 * math.cos(a), my + 55 * math.sin(a), 2.2, 2.2, th["accent"], op=0.75)

    for r, color, op in ((74, th["glow"], 0.10), (60, th["glow"], 0.16), (49, th["moon"], 0.28)):
        b.ell(mx, my, r, r, color, op=op)
    b.ell(mx, my, 40, 40, th["moon"])

    if style == "blood":
        for x, y, r in ((440, 145, 7), (468, 135, 5), (473, 163, 8), (449, 172, 4), (459, 151, 3)):
            b.ell(x, y, r, r, "#68101B", "#8E2029", 1)

    stars = th.get("stars")
    if stars:
        rnd = random.Random(2026)
        pts = [p for p in STAR_SEEDS if not (410 < p[0] < 505 and 100 < p[1] < 200)]
        for _ in range(int(max(0, (b.vw * b.vh) / (600 * 800) - 1) * 26)):
            x, y = rnd.uniform(b.vx0, b.vx1), rnd.uniform(b.vy0, 470)
            if not (400 < x < 515 and 90 < y < 210) and not (0 <= x <= 600 and 0 <= y <= 300):
                pts.append((x, y))
        for i, (x, y) in enumerate(pts):
            if i % 3 == 0:
                with b.group(anim=a_twinkle(2.0 + (i % 5) * 0.45, (i * 0.37) % 3, 0.2)):
                    b.ell(x, y, 1.9, 1.9, stars)
            else:
                b.ell(x, y, 1.7, 1.7, stars)


def _ridges(b):
    for color, ridge in b.theme.get("ridges", ()):
        b.ground_polygon(ridge, color)
    if b.vy1 > 790:
        b.rect(
            b.vx0 - 30, 790, b.vw + 60, b.vy1 - 790 + 40,
            blend_colors(b.theme["shadow"], b.theme["bottom"], 0.15),
        )


def _frame(b):
    accent = b.theme["accent"]
    x0, y0, x1, y1 = b.vx0, b.vy0, b.vx1, b.vy1
    b.rect(x0 + 16, y0 + 16, b.vw - 32, b.vh - 32, None, accent, 1.5)
    b.rect(x0 + 22, y0 + 22, b.vw - 44, b.vh - 44, None, accent, 1.0, op=0.5)
    for cx, cy in ((x0 + 22, y0 + 22), (x1 - 22, y0 + 22), (x0 + 22, y1 - 22), (x1 - 22, y1 - 22)):
        b.poly([(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)], accent)


def _qr_layer(b, matrix, caption="SCAN TO RSVP"):
    n = len(matrix)
    card_x, card_y, card_w, card_h = 482.0, 668.0, 92.0, 100.0
    b.rect(card_x, card_y, card_w, card_h, "#FFFDF8", b.theme["accent"], 1.5, r=8.0)

    q_box = 64.0
    qx = card_x + (card_w - q_box) / 2.0
    qy = card_y + 6.0
    mod = q_box / n
    dark = b.theme["shadow"]

    with b.group():
        for r, c, length in qr_runs(matrix):
            b.rect(qx + c * mod, qy + r * mod, length * mod, mod, dark, crisp=True)

    b.line([(card_x + 10, card_y + 75), (card_x + card_w - 10, card_y + 75)], b.theme["accent"], 0.8, 0.65)
    clean_caption = (caption or "SCAN TO RSVP").strip().upper()
    cap_size = fit_size(clean_caption, "sans", 7.6, card_w - 12, 6.0, tracking=0.25)
    b.text(
        card_x + card_w / 2.0,
        card_y + 87.5,
        clean_caption,
        cap_size,
        dark,
        "sans",
        anchor="middle",
        tracking=0.25,
    )


def _perk_line(extras, labels):
    parts = []
    table = (extras.get("table") or "").strip()
    if table:
        parts.append(f"{labels['table_label']} {table}".strip().upper())
    plus = (extras.get("plus_one") or "").strip()
    if plus:
        parts.append(plus.upper() if not plus.lower().startswith("+") else plus)
    return "  •  ".join(parts)


def build_backdrop_scene(theme_name=DEFAULT_THEME, preset=None, decorations=None, animated=True):
    """Build only the sky, scenery, mascot, and props (shared with web preview assets)."""
    preset = preset if hasattr(preset, "px") else get_preset(preset)
    theme = THEMES.get(theme_name, THEMES[DEFAULT_THEME])
    decos = DEFAULT_DECORATIONS if decorations is None else decorations
    b = Scene(preset, theme, animated, title=theme_name, description=theme.get("tagline", ""))
    _sky(b)
    _ridges(b)
    theme["scenery"](b)
    if theme.get("cobwebs"):
        sprites.cobweb(b, b.vx0, b.vy0, False)
        sprites.cobweb(b, b.vx1, b.vy0, True)
    sprites.mascot(b, theme)
    for deco_id, deco in decos.items():
        sprites.draw_decoration(b, deco["kind"], deco["x"], deco["y"], float(deco.get("scale", 1.0)), theme, deco_id=deco_id)
    return b


def build_scene(values, theme_name=DEFAULT_THEME, decorations=None, qr_url=None,
                preset=None, animated=True, extras=None, labels=None, title_family="gothic"):
    """Compose the complete invitation."""
    preset = preset if hasattr(preset, "px") else get_preset(preset)
    theme = THEMES.get(theme_name, THEMES[DEFAULT_THEME])
    extras = extras or {}
    lab = dict(DEFAULT_LABELS)
    lab.update({k: v for k, v in (labels or {}).items() if v is not None and v.strip()})
    decorations = decorations or {}
    if title_family not in FONT_STACKS:
        title_family = "gothic"

    matrix = qr_for(qr_url) if qr_url else None
    if matrix is not None:
        decorations = nudge_clear_of_qr(decorations)

    title = (values.get("Event Title") or "").strip() or "KIROWEEN"
    guest = (values.get("Guest Name") or "").strip() or "Honored Guest"
    b = Scene(
        preset,
        theme,
        animated,
        title=f"{title} — invitation for {guest}",
        description=f"{title}, {values.get('Date', '')} {values.get('Time', '')} at {values.get('Location', '')}".strip(),
    )

    _sky(b)
    _ridges(b)
    theme["scenery"](b)
    if theme.get("cobwebs"):
        sprites.cobweb(b, b.vx0, b.vy0, False)
        sprites.cobweb(b, b.vx1, b.vy0, True)
    sprites.mascot(b, theme)
    for deco_id, deco in decorations.items():
        sprites.draw_decoration(b, deco["kind"], deco["x"], deco["y"], float(deco.get("scale", 1.0)), theme, deco_id=deco_id)
    _frame(b)
    if matrix is not None:
        _qr_layer(b, matrix, lab["qr_caption"])
    _layout_text(b, values, guest, extras, lab, matrix is not None, title_family=title_family)
    return b


def _layout_text(b, values, guest, extras, lab, qr_active, title_family="gothic"):
    th = b.theme
    stroke = th["shadow"]
    ban, plq = BANNER, plaque_box(qr_active)

    def get(key, default=""):
        return (values.get(key) or "").strip() or default

    eyebrow = lab["header"].strip().upper()
    b.text(300, EYEBROW_Y, eyebrow, fit_size(eyebrow, "sans", 13, 490, tracking=3.0),
           th["invite_text"], "sans", stroke, 2.4, tracking=3.0)
    title = get("Event Title", "KIROWEEN")
    tsize = fit_size(title, title_family, 60, 505, tracking=2.5)
    flick = a_color([th["title_text"], th["title_flicker"], th["title_text"], th["title_flicker"], th["title_text"]],
                    [0, 0.12, 0.45, 0.58, 1.0], 3.4)
    b.text(300, TITLE_Y, title, tsize, th["title_text"], title_family, stroke, 4.5,
           anim=flick, tracking=2.5, glow=True)
    subtitle = get("Subtitle", "A NIGHT OF HAUNTS & DELIGHTS").upper()
    b.text(300, SUBTITLE_Y, subtitle, fit_size(subtitle, "sans", 13, 490, tracking=2.6),
           th["subtitle_text"], "sans", stroke, 3.0, tracking=2.6)

    b.rect(ban["x1"], ban["y1"], ban["x2"] - ban["x1"], ban["y2"] - ban["y1"], th["plaque_bg"],
           th["accent"], 1.3, 0.80, r=12)
    for bx in (ban["x1"], ban["x2"]):
        my = (ban["y1"] + ban["y2"]) / 2
        b.poly([(bx, my - 6), (bx + 6, my), (bx, my + 6), (bx - 6, my)], th["accent"])
    date_time = "  •  ".join(v for v in (get("Date"), get("Time")) if v) or "October 31  •  7:00 PM"
    b.text(ban["cx"], 338, date_time, fit_size(date_time, "serif", 22, 392, tracking=1.0),
           th["title_text"], "serif", stroke, 3.0, tracking=1.0)
    b.line([(150, 356), (450, 356)], th["accent"], 1.0, 0.8)
    location = get("Location", "The Old Manor")
    b.text(ban["cx"], 377, location, fit_size(location, "serif", 19, 392, tracking=0.8),
           th["invite_text"], "serif", stroke, 2.6, tracking=0.8)

    b.rect(plq["x1"], plq["y1"], plq["x2"] - plq["x1"], plq["y2"] - plq["y1"], th["plaque_bg"],
           th["accent"], 1.3, 0.84, r=14)
    perk = _perk_line(extras, lab)
    dress = (extras.get("dress_code") or "").strip()
    details = f"{lab['dress_label'].strip().upper()}: {dress}".strip() if dress else get("Details")
    prefix = lab["guest_prefix"].strip().upper()
    mw = plq["max_w"]
    lines = [
        (prefix, "sans", fit_size(prefix, "sans", 11, mw, tracking=2.4), th["invite_text"], 2.2, 2.4),
        (guest, "engraved", fit_size(guest, "engraved", 26, mw, tracking=1.5), th["footer_text"], 3.2, 1.5),
    ]
    if perk:
        lines.append((perk, "sans", fit_size(perk, "sans", 12, mw, tracking=1.8), th["invite_text"], 2.2, 1.8))
    if details:
        lines.append((details, "sans", fit_size(details, "sans", 12, mw, tracking=1.2), th["footer_muted"], 2.2, 1.2))
    gap = 8.0
    total = sum(s for _, _, s, _, _, _ in lines) + gap * (len(lines) - 1)
    y = (plq["y1"] + plq["y2"]) / 2 - total / 2
    for text, fam, size, color, sw, trk in lines:
        b.text(plq["cx"], y + size / 2, text, size, color, fam, stroke, sw, tracking=trk)
        y += size + gap


# ==========================================================================
# Fonts shared by the SVG and PNG backends
# ==========================================================================
_EMBEDDABLE = {
    "PirataOne-Regular": ("Pirata One", "gothic"),
    "UnifrakturCook-Bold": ("UnifrakturCook", "blackletter"),
    "UnifrakturMaguntia-Book": ("UnifrakturMaguntia", "blackletter"),
    "UnifrakturMaguntia-Regular": ("UnifrakturMaguntia", "blackletter"),
    "MetalMania-Regular": ("Metal Mania", "spooky"),
    "Creepster-Regular": ("Creepster", "spooky"),
    "Cinzel-Bold": ("Cinzel", "serif"),
    "CinzelDecorative-Bold": ("Cinzel Decorative", "engraved"),
    "PlusJakartaSans-Bold": ("Plus Jakarta Sans", "sans"),
}


def bundled_fonts():
    found = {}
    if FONT_DIR.is_dir():
        for path in sorted(FONT_DIR.iterdir()):
            if path.suffix.lower() in (".ttf", ".otf", ".woff2") and path.stem in _EMBEDDABLE:
                found[_EMBEDDABLE[path.stem][0]] = path
    return found


# ==========================================================================
# SVG backend
# ==========================================================================
def _fmt(v):
    text = f"{v:.2f}".rstrip("0").rstrip(".")
    return text if text not in ("-0", "") else "0"


def _pts(points):
    return " ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in points)


def _paint(node, attrs):
    attrs["fill"] = node["fill"] if node.get("fill") else "none"
    if node.get("stroke"):
        attrs["stroke"] = node["stroke"]
        attrs["stroke-width"] = _fmt(node.get("sw", 1))
    if node.get("op", 1.0) < 1.0:
        attrs["opacity"] = _fmt(node["op"])


def _anim_children(parent, anim):
    keys = ";".join(_fmt(k) for k in anim["keys"])
    common = {
        "dur": f"{_fmt(anim['dur'])}s",
        "begin": f"-{_fmt(anim.get('delay', 0.0))}s",
        "repeatCount": "indefinite",
        "keyTimes": keys,
    }
    attr = anim["attr"]
    if attr == "translate":
        vals = ";".join(f"{_fmt(x)} {_fmt(y)}" for x, y in anim["values"])
        ET.SubElement(parent, f"{{{SVG_NS}}}animateTransform",
                      {"attributeName": "transform", "type": "translate", "values": vals, **common})
    elif attr == "rotate":
        cx, cy = anim["center"]
        vals = ";".join(f"{_fmt(a)} {_fmt(cx)} {_fmt(cy)}" for a in anim["values"])
        ET.SubElement(parent, f"{{{SVG_NS}}}animateTransform",
                      {"attributeName": "transform", "type": "rotate", "values": vals, **common})
    else:
        vals = ";".join(_fmt(v) if not isinstance(v, str) else v for v in anim["values"])
        ET.SubElement(parent, f"{{{SVG_NS}}}animate", {"attributeName": attr, "values": vals, **common})


def _svg_node(parent, node):
    k = node["k"]
    ns = lambda name: f"{{{SVG_NS}}}{name}"
    if k == "g":
        attrs = {}
        if node.get("op", 1.0) < 1.0:
            attrs["opacity"] = _fmt(node["op"])
        if node.get("transform"):
            attrs["transform"] = node["transform"]
        g = ET.SubElement(parent, ns("g"), attrs)
        if node.get("anim"):
            _anim_children(g, node["anim"])
        for kid in node["kids"]:
            _svg_node(g, kid)
        return
    if k == "grad":
        attrs = {
            "x": _fmt(node["x"]), "y": _fmt(node["y"]),
            "width": _fmt(node["w"]), "height": _fmt(node["h"]),
            "fill": "url(#sky)",
        }
        ET.SubElement(parent, ns("rect"), attrs)
        return
    attrs = {}
    _paint(node, attrs)
    if k == "poly":
        attrs["points"] = _pts(node["pts"])
        attrs["stroke-linejoin"] = "round"
        ET.SubElement(parent, ns("polygon"), attrs)
    elif k == "line":
        attrs.update({
            "points": _pts(node["pts"]), "fill": "none", "stroke": node["stroke"],
            "stroke-width": _fmt(node["sw"]), "stroke-linecap": "round", "stroke-linejoin": "round",
        })
        ET.SubElement(parent, ns("polyline"), attrs)
    elif k == "rect":
        attrs.update({
            "x": _fmt(node["x"]), "y": _fmt(node["y"]),
            "width": _fmt(node["w"]), "height": _fmt(node["h"]),
        })
        if node.get("r"):
            attrs["rx"] = attrs["ry"] = _fmt(node["r"])
        if node.get("crisp"):
            attrs["shape-rendering"] = "crispEdges"
        ET.SubElement(parent, ns("rect"), attrs)
    elif k == "ell":
        attrs.update({
            "cx": _fmt(node["cx"]), "cy": _fmt(node["cy"]),
            "rx": _fmt(node["rx"]), "ry": _fmt(node["ry"]),
        })
        ET.SubElement(parent, ns("ellipse"), attrs)
    elif k == "text":
        size = node["size"]
        fam = node["fam"]
        display_families = {"gothic", "blackletter", "spooky", "engraved"}
        attrs = {
            "x": _fmt(node["x"]),
            "y": _fmt(node["y"] + size * BASELINE_SHIFT),
            "text-anchor": node["anchor"],
            "font-family": FONT_STACKS[fam],
            "font-size": _fmt(size),
            "font-weight": "normal" if fam in display_families else "bold",
            "fill": node["fill"],
        }
        if node.get("tracking"):
            attrs["letter-spacing"] = _fmt(node["tracking"])
        if node.get("glow"):
            attrs["filter"] = "url(#title-glow)"
        if node.get("stroke") and node.get("sw"):
            attrs.update({
                "stroke": node["stroke"], "stroke-width": _fmt(node["sw"]),
                "stroke-linejoin": "round", "paint-order": "stroke",
            })
        el = ET.SubElement(parent, ns("text"), attrs)
        el.text = node["t"]
        if node.get("anim"):
            _anim_children(el, node["anim"])


def render_svg(scene, include_zoom_script=True, embed_fonts_import=True):
    """Serialise a scene to valid XML SVG with explicit dimensions and CDATA blocks."""
    out_dims = scene.preset.svg_px or scene.preset.px
    root = ET.Element(f"{{{SVG_NS}}}svg", {
        "width": str(int(out_dims[0])),
        "height": str(int(out_dims[1])),
        "viewBox": f"{_fmt(scene.vx0)} {_fmt(scene.vy0)} {_fmt(scene.vw)} {_fmt(scene.vh)}",
        "preserveAspectRatio": "xMidYMid meet",
        "style": "background:#0c0814;display:block;margin:0 auto;cursor:zoom-in;user-select:none;",
        "role": "img",
    })
    ET.SubElement(root, f"{{{SVG_NS}}}title").text = scene.title
    if scene.description:
        ET.SubElement(root, f"{{{SVG_NS}}}desc").text = scene.description
    defs = ET.SubElement(root, f"{{{SVG_NS}}}defs")
    grad = ET.SubElement(defs, f"{{{SVG_NS}}}linearGradient",
                         {"id": "sky", "x1": "0", "y1": "0", "x2": "0", "y2": "1"})
    ET.SubElement(grad, f"{{{SVG_NS}}}stop", {"offset": "0%", "stop-color": scene.theme["top"]})
    ET.SubElement(grad, f"{{{SVG_NS}}}stop", {"offset": "100%", "stop-color": scene.theme["bottom"]})

    flt = ET.SubElement(defs, f"{{{SVG_NS}}}filter",
                        {"id": "title-glow", "x": "-20%", "y": "-20%", "width": "140%", "height": "140%"})
    ET.SubElement(flt, f"{{{SVG_NS}}}feDropShadow", {
        "dx": "0", "dy": "3", "stdDeviation": "4",
        "flood-color": scene.theme["glow"], "flood-opacity": "0.55",
    })

    css = [_GOOGLE_FONTS_IMPORT] if embed_fonts_import else []
    for family, path in bundled_fonts().items():
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        ext = path.suffix.lower()
        mime = "font/woff2" if ext == ".woff2" else ("font/otf" if ext == ".otf" else "font/ttf")
        css.append(f"@font-face{{font-family:'{family}';src:url(data:{mime};base64,{data});}}")
    if css:
        style_el = ET.SubElement(defs, f"{{{SVG_NS}}}style", {"type": "text/css"})
        style_el.text = "__KIROWEEN_STYLE_CDATA__"

    for node in scene.nodes:
        _svg_node(root, node)

    if include_zoom_script:
        script_el = ET.SubElement(root, f"{{{SVG_NS}}}script", {"type": "application/ecmascript"})
        script_el.text = "__KIROWEEN_SCRIPT_CDATA__"

    xml_str = ET.tostring(root, encoding="unicode")
    if css:
        safe_css = "\n".join(css).replace("]]>", "] ]>")
        xml_str = xml_str.replace("__KIROWEEN_STYLE_CDATA__", f"<![CDATA[\n{safe_css}\n]]>")
    if include_zoom_script:
        safe_js = _SVG_ZOOM_SCRIPT.replace("]]>", "] ]>")
        xml_str = xml_str.replace("__KIROWEEN_SCRIPT_CDATA__", f"<![CDATA[\n{safe_js}\n]]>")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + xml_str


# ==========================================================================
# Pillow PNG backend
# ==========================================================================
_PIL_FONT_FILES = {
    "gothic": ["PirataOne-Regular.ttf", "UnifrakturCook-Bold.ttf", "UnifrakturMaguntia-Regular.ttf",
               "UnifrakturMaguntia-Book.ttf", "OLDENGL.TTF", "ITCBLKAD.TTF", "CinzelDecorative-Bold.ttf",
               "Cinzel-Bold.ttf", "DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf", "timesbd.ttf"],
    "blackletter": ["UnifrakturMaguntia-Regular.ttf", "UnifrakturMaguntia-Book.ttf", "UnifrakturCook-Bold.ttf",
                    "OLDENGL.TTF", "ITCBLKAD.TTF", "PirataOne-Regular.ttf", "timesbd.ttf"],
    "spooky": ["Creepster-Regular.ttf", "MetalMania-Regular.ttf", "CHILLER.TTF",
               "PirataOne-Regular.ttf", "timesbd.ttf"],
    "engraved": ["CinzelDecorative-Bold.ttf", "Cinzel-Bold.ttf", "ALGER.TTF",
                 "GABRIOLA.TTF", "DejaVuSerif-Bold.ttf", "timesbd.ttf"],
    "serif": ["Cinzel-Bold.ttf", "CinzelDecorative-Bold.ttf", "GABRIOLA.TTF",
              "DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf", "timesbd.ttf"],
    "sans": ["PlusJakartaSans-Bold.ttf", "Cinzel-Bold.ttf", "Inter-Bold.ttf", "DejaVuSans-Bold.ttf",
             "LiberationSans-Bold.ttf", "arialbd.ttf"],
}

_TRANSFORM_RE = re.compile(r"(translate|rotate)\(([^)]+)\)")


def _parse_transforms(transform_str):
    ops = []
    if not transform_str:
        return ops
    for fn, args_str in _TRANSFORM_RE.findall(transform_str):
        nums = [float(v) for v in args_str.replace(",", " ").split()]
        ops.append((fn, nums))
    return ops


def _apply_ops(x, y, ops):
    for fn, nums in reversed(ops):
        if fn == "translate":
            dx = nums[0]
            dy = nums[1] if len(nums) > 1 else 0.0
            x, y = x + dx, y + dy
        elif fn == "rotate":
            deg = nums[0]
            cx = nums[1] if len(nums) > 1 else 0.0
            cy = nums[2] if len(nums) > 2 else 0.0
            rad = math.radians(deg)
            rx, ry = x - cx, y - cy
            x = cx + rx * math.cos(rad) - ry * math.sin(rad)
            y = cy + rx * math.sin(rad) + ry * math.cos(rad)
    return x, y


def _load_font(ImageFont, family, px):
    px = max(6, int(round(px)))
    candidates = [str(FONT_DIR / n) for n in _PIL_FONT_FILES[family]] + _PIL_FONT_FILES[family]
    for name in candidates:
        try:
            return ImageFont.truetype(name, px)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=px)
    except TypeError:
        return ImageFont.load_default()


def render_png(scene, supersample=2, capture_time_sec=2.4, ensure_peak_flash=True):
    """Render an invitation Scene to high-res PNG bytes with active effects baked."""
    try:
        from PIL import Image, ImageDraw, ImageFont, ImageOps
    except ImportError as error:
        raise RuntimeError("PNG export needs Pillow:  pip install pillow") from error

    snapshot = bake_scene_for_snapshot(scene, capture_time_sec=capture_time_sec, ensure_peak_flash=ensure_peak_flash)
    out_w, out_h = snapshot.preset.px
    ss = max(1, int(supersample))
    W, H = out_w * ss, out_h * ss
    k = W / snapshot.vw

    def screen_pt(x, y, ops):
        px, py = _apply_ops(x, y, ops)
        return (px - snapshot.vx0) * k, (py - snapshot.vy0) * k

    img = Image.new("RGBA", (W, H), (*hex_to_rgb(snapshot.theme["top"]), 255))
    font_cache = {}

    def font(family, size):
        key = (family, round(size * k))
        if key not in font_cache:
            font_cache[key] = _load_font(ImageFont, family, size * k)
        return font_cache[key]

    def composite(bbox, painter):
        x0, y0, x1, y1 = (int(math.floor(bbox[0])), int(math.floor(bbox[1])),
                          int(math.ceil(bbox[2])), int(math.ceil(bbox[3])))
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if x1 <= x0 or y1 <= y0:
            return
        layer = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        painter(ImageDraw.Draw(layer), x0, y0)
        img.alpha_composite(layer, dest=(x0, y0))

    def rgba(color, op):
        return (*hex_to_rgb(color), int(round(255 * max(0.0, min(1.0, op)))))

    def draw(node, inherited=1.0, ops=()):
        kind = node["k"]
        if kind == "g":
            op_next = inherited * node.get("op", 1.0)
            if op_next <= 0.01:
                return
            next_ops = list(ops) + _parse_transforms(node.get("transform"))
            for kid in node["kids"]:
                draw(kid, op_next, next_ops)
            return
        if kind == "grad":
            band = Image.linear_gradient("L").resize((1, H), Image.BILINEAR)
            top, bottom = hex_to_rgb(node["c1"]), hex_to_rgb(node["c2"])
            colored = ImageOps.colorize(band, black=top, white=bottom).convert("RGBA")
            img.alpha_composite(colored.resize((W, H)))
            return
        op = node.get("op", 1.0) * inherited
        if op <= 0.01:
            return
        sw = max(1.0, node.get("sw", 1.0) * k) if node.get("stroke") else 0
        pad = sw + 2
        if kind == "poly":
            pts = [screen_pt(x, y, ops) for x, y in node["pts"]]
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            fill = rgba(node["fill"], op) if node.get("fill") else None
            outline = rgba(node["stroke"], op) if node.get("stroke") else None

            def painter(d, ox, oy, pts=pts, fill=fill, outline=outline):
                local = [(x - ox, y - oy) for x, y in pts]
                if fill:
                    d.polygon(local, fill=fill)
                if outline:
                    d.line(local + [local[0]], fill=outline, width=int(round(sw)), joint="curve")
            composite((min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad), painter)
        elif kind == "line":
            pts = [screen_pt(x, y, ops) for x, y in node["pts"]]
            width = max(1, int(round(node["sw"] * k)))
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            color = rgba(node["stroke"], op)

            def painter(d, ox, oy, pts=pts, width=width, color=color):
                local = [(x - ox, y - oy) for x, y in pts]
                d.line(local, fill=color, width=width, joint="curve")
                if width > 2:
                    r = width / 2.0
                    for x, y in (local[0], local[-1]):
                        d.ellipse([x - r, y - r, x + r, y + r], fill=color)
            composite((min(xs) - width, min(ys) - width, max(xs) + width, max(ys) + width), painter)
        elif kind == "rect":
            if any(fn == "rotate" for fn, _ in ops):
                corners = [
                    (node["x"], node["y"]),
                    (node["x"] + node["w"], node["y"]),
                    (node["x"] + node["w"], node["y"] + node["h"]),
                    (node["x"], node["y"] + node["h"]),
                ]
                pts = [screen_pt(px, py, ops) for px, py in corners]
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                fill = rgba(node["fill"], op) if node.get("fill") else None
                outline = rgba(node["stroke"], op) if node.get("stroke") else None

                def painter_rot(d, ox, oy, pts=pts, fill=fill, outline=outline):
                    local = [(x - ox, y - oy) for x, y in pts]
                    if fill:
                        d.polygon(local, fill=fill)
                    if outline:
                        d.line(local + [local[0]], fill=outline, width=max(1, int(round(sw))))
                composite((min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad), painter_rot)
                return

            x0, y0 = screen_pt(node["x"], node["y"], ops)
            x1, y1 = screen_pt(node["x"] + node["w"], node["y"] + node["h"], ops)
            fill = rgba(node["fill"], op) if node.get("fill") else None
            outline = rgba(node["stroke"], op) if node.get("stroke") else None
            radius = node.get("r", 0) * k
            w_stroke = max(1, int(round(sw))) if outline else 0

            def painter(d, ox, oy, box=(x0, y0, x1, y1), fill=fill, outline=outline, radius=radius, w_stroke=w_stroke):
                local = [box[0] - ox, box[1] - oy, box[2] - ox - 1, box[3] - oy - 1]
                if radius > 0:
                    d.rounded_rectangle(local, radius=radius, fill=fill, outline=outline, width=w_stroke)
                else:
                    d.rectangle(local, fill=fill, outline=outline, width=w_stroke)
            composite((x0 - pad, y0 - pad, x1 + pad, y1 + pad), painter)
        elif kind == "ell":
            cx, cy = screen_pt(node["cx"], node["cy"], ops)
            rx, ry = node["rx"] * k, node["ry"] * k
            fill = rgba(node["fill"], op) if node.get("fill") else None
            outline = rgba(node["stroke"], op) if node.get("stroke") else None
            w_stroke = max(1, int(round(sw))) if outline else 0

            def painter(d, ox, oy, c=(cx, cy, rx, ry), fill=fill, outline=outline, w_stroke=w_stroke):
                d.ellipse([c[0] - c[2] - ox, c[1] - c[3] - oy, c[0] + c[2] - ox, c[1] + c[3] - oy],
                          fill=fill, outline=outline, width=w_stroke)
            composite((cx - rx - pad, cy - ry - pad, cx + rx + pad, cy + ry + pad), painter)
        elif kind == "text":
            f = font(node["fam"], node["size"])
            tx, base_y = screen_pt(node["x"], node["y"] + node["size"] * BASELINE_SHIFT, ops)
            stroke_w = int(round(node.get("sw", 0) * k)) if node.get("stroke") else 0
            fill = rgba(node["fill"], op)
            width = f.getlength(node["t"]) if hasattr(f, "getlength") else len(node["t"]) * node["size"] * 0.6 * k
            pad_t = stroke_w + node["size"] * k

            def painter(d, ox, oy, x=tx, y=base_y):
                d.text((x - ox, y - oy), node["t"], font=f, fill=fill, anchor="ms",
                       stroke_width=stroke_w, stroke_fill=rgba(node["stroke"], op) if stroke_w else None)
            composite((tx - width / 2 - pad_t, base_y - pad_t * 1.4,
                       tx + width / 2 + pad_t, base_y + pad_t * 0.6), painter)

    for node in snapshot.nodes:
        draw(node)

    final = img.convert("RGB")
    if ss > 1:
        final = final.resize((out_w, out_h), Image.LANCZOS)
    buffer = BytesIO()
    save_args = {"format": "PNG", "optimize": False}
    if snapshot.preset.dpi:
        save_args["dpi"] = (snapshot.preset.dpi, snapshot.preset.dpi)
    final.save(buffer, **save_args)
    return buffer.getvalue()
