"""Scene model -- the single source of truth for every Kiroween renderer.

Everything that appears on an invitation (sky, scenery, mascot, decorations,
QR code, frame, and text) is described once as a tree of primitives in
"card space" (a 600 x 800 design canvas). The SVG exporter, the Pillow PNG
exporter, and the Tkinter live preview walk the exact same scene tree.
"""
import copy
import math
import re
from contextlib import contextmanager
from dataclasses import dataclass

CARD_W, CARD_H = 600.0, 800.0


@dataclass(frozen=True)
class SizePreset:
    name: str
    px: tuple                 # raster export size (width, height)
    svg_px: tuple = None      # SVG width/height attributes (defaults to px)
    mm: tuple = None          # physical size for print presets
    dpi: int = None
    top_bias: float = 0.55    # share of extra height placed above the card art

    @property
    def aspect(self):
        return self.px[0] / self.px[1]

    @property
    def slug(self):
        return slugify(self.name.split("(")[0])


PRESETS = (
    SizePreset("Portrait Invitation (800×1120)", (800, 1120), svg_px=(800, 1120)),
    SizePreset("Card 3:4 (600×800)", (1200, 1600), svg_px=(600, 800)),
    SizePreset("Instagram Story (1080×1920)", (1080, 1920), top_bias=0.62),
    SizePreset("Square Post (1080×1080)", (1080, 1080)),
    SizePreset("Landscape Pass (1200×675)", (1200, 675)),
    SizePreset("A5 print (148×210 mm)", (1748, 2480), mm=(148, 210), dpi=300, top_bias=0.6),
    SizePreset("A6 print (105×148 mm)", (1240, 1748), mm=(105, 148), dpi=300, top_bias=0.6),
)
PRESET_BY_NAME = {p.name: p for p in PRESETS}
DEFAULT_PRESET = PRESETS[0]


def get_preset(name):
    if not name:
        return DEFAULT_PRESET
    if name in PRESET_BY_NAME:
        return PRESET_BY_NAME[name]
    low = name.strip().lower()
    for preset in PRESETS:
        if preset.name.lower().startswith(low) or preset.slug == low:
            return preset
    return DEFAULT_PRESET


def view_box(preset):
    """Visible region ``(x0, y0, w, h)`` of card space for a preset."""
    aspect = preset.aspect
    if aspect < CARD_W / CARD_H - 1e-9:
        vw = CARD_W
        vh = CARD_W / aspect
        return 0.0, -(vh - CARD_H) * preset.top_bias, vw, vh
    vh = CARD_H
    vw = CARD_H * aspect
    return -(vw - CARD_W) / 2.0, 0.0, vw, vh


def hex_to_rgb(color):
    color = color.lstrip("#")
    return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))


def blend_colors(start, end, amount):
    a, b = hex_to_rgb(start), hex_to_rgb(end)
    amount = min(1.0, max(0.0, amount))
    return "#{:02X}{:02X}{:02X}".format(*[round(x + (y - x) * amount) for x, y in zip(a, b)])


def slugify(value):
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", (value or "").strip().lower()).strip("-")
    return cleaned or "guest"


_SERIF_BOLD_W = (
    348, 439, 521, 838, 696, 950, 903, 306, 473, 473, 523, 838, 348, 415, 348, 365, 696,
    696, 696, 696, 696, 696, 696, 696, 696, 696, 369, 369, 838, 838, 838, 586, 1000, 776,
    845, 796, 867, 762, 710, 854, 945, 468, 473, 869, 703, 1107, 914, 871, 752, 871, 831,
    722, 744, 872, 776, 1123, 776, 714, 730, 473, 365, 473, 838, 500, 500, 648, 699, 609,
    699, 636, 430, 699, 727, 380, 362, 693, 380, 1058, 727, 667, 699, 699, 527, 563, 462,
    727, 581, 861, 596, 581, 568, 643, 364, 643, 838,
)

_SANS_BOLD_W = (
    348, 456, 521, 838, 696, 1002, 872, 306, 457, 457, 523, 838, 380, 415, 380, 365, 696,
    696, 696, 696, 696, 696, 696, 696, 696, 696, 400, 400, 838, 838, 838, 580, 1000, 774,
    762, 734, 830, 683, 683, 821, 837, 372, 372, 775, 637, 995, 837, 850, 733, 850, 770,
    720, 682, 812, 774, 1103, 771, 724, 725, 457, 365, 457, 838, 500, 500, 675, 716, 593,
    716, 678, 435, 716, 712, 343, 343, 665, 343, 1042, 712, 687, 716, 716, 493, 595, 478,
    712, 652, 924, 645, 652, 582, 712, 365, 712, 838,
)

FONT_STACKS = {
    "gothic": (
        "'Pirata One','UnifrakturCook','UnifrakturMaguntia','Grenze Gotisch',"
        "'Metal Mania','Cinzel Decorative','Old English Text MT','Blackadder ITC',"
        "'Cinzel','Palatino Linotype','Book Antiqua',Palatino,'Times New Roman',serif"
    ),
    "blackletter": (
        "'UnifrakturMaguntia','UnifrakturCook','Old English Text MT','Pirata One',"
        "'Cinzel Decorative','Palatino Linotype',serif"
    ),
    "spooky": (
        "'Creepster','Metal Mania','Chiller','Pirata One','Cinzel Decorative',"
        "'Trebuchet MS',fantasy,serif"
    ),
    "engraved": (
        "'Cinzel Decorative','Cinzel','Algerian','Palatino Linotype','Book Antiqua',"
        "Palatino,'Times New Roman',serif"
    ),
    "serif": (
        "'Cinzel','Palatino Linotype','Book Antiqua',Palatino,'Times New Roman',"
        "'Liberation Serif','DejaVu Serif',serif"
    ),
    "sans": (
        "'Plus Jakarta Sans','Cinzel','Inter','Helvetica Neue',Helvetica,Arial,"
        "'Liberation Sans','DejaVu Sans',sans-serif"
    ),
}

TITLE_FONT_STYLES = {
    "Gothic Pirate (Pirata One)": "gothic",
    "Medieval Blackletter (Unifraktur)": "blackletter",
    "Spooky Horror (Creepster / Metal)": "spooky",
    "Engraved Royal (Cinzel Decorative)": "engraved",
}


def text_width(text, size, family="sans", tracking=0.0):
    table = _SANS_BOLD_W if family == "sans" else _SERIF_BOLD_W
    total = 0
    for ch in text:
        o = ord(ch)
        if 32 <= o < 127:
            total += table[o - 32]
        else:
            total += 700 if ch.isalpha() else 900
    extra = max(0, len(text) - 1) * tracking
    return total * size / 1000.0 + extra


def fit_size(text, family, base, max_width, min_size=8.0, tracking=0.0):
    """Largest size <= ``base`` whose conservative width fits ``max_width``."""
    if not text:
        return float(base)
    width = text_width(text, base, family, tracking=tracking)
    if width <= max_width:
        return float(base)
    return round(max(min_size, base * max_width / width), 1)


def a_opacity(values, keys, dur, delay=0.0):
    return {"attr": "opacity", "values": list(values), "keys": list(keys),
            "dur": float(dur), "delay": float(delay)}


def a_twinkle(dur, delay=0.0, lo=0.25):
    return a_opacity([1.0, lo, 1.0], [0, 0.5, 1], dur, delay)


def a_flicker(dur, delay=0.0, lo=0.72):
    return a_opacity(
        [1.0, lo + 0.15, 1.0, lo, 0.95, lo + 0.08, 1.0],
        [0, 0.12, 0.3, 0.46, 0.63, 0.82, 1.0], dur, delay)


def a_flash(dur, delay=0.0):
    return a_opacity([0, 0, 1, 0.1, 0.85, 0, 0], [0, 0.55, 0.57, 0.6, 0.63, 0.7, 1.0], dur, delay)


def a_float(dy, dur, delay=0.0, dx=0.0, steps=8):
    values = []
    for i in range(steps + 1):
        wave = math.sin(2 * math.pi * i / steps)
        values.append((round(dx * wave, 2), round(dy * wave, 2)))
    return {"attr": "translate", "values": values,
            "keys": [i / steps for i in range(steps + 1)], "dur": float(dur), "delay": float(delay)}


def a_sway(deg, cx, cy, dur, delay=0.0):
    return {"attr": "rotate", "values": [0.0, deg, 0.0, -deg, 0.0], "keys": [0, .25, .5, .75, 1],
            "center": (cx, cy), "dur": float(dur), "delay": float(delay)}


def a_spin(cx, cy, dur, deg=360.0):
    return {"attr": "rotate", "values": [0.0, deg], "keys": [0, 1],
            "center": (cx, cy), "dur": float(dur), "delay": 0.0}


def a_color(values, keys, dur, delay=0.0):
    return {"attr": "fill", "values": list(values), "keys": list(keys),
            "dur": float(dur), "delay": float(delay)}


def eval_anim(anim, t):
    dur = max(0.001, float(anim["dur"]))
    phase = ((t + anim.get("delay", 0.0)) % dur) / dur
    keys, values = anim["keys"], anim["values"]
    for i in range(len(keys) - 1):
        if keys[i] <= phase <= keys[i + 1]:
            span = keys[i + 1] - keys[i]
            f = 0.0 if span <= 0 else (phase - keys[i]) / span
            a, b = values[i], values[i + 1]
            if isinstance(a, tuple):
                return tuple(x + (y - x) * f for x, y in zip(a, b))
            if isinstance(a, str):
                return blend_colors(a, b, f)
            return a + (b - a) * f
    return values[-1]


def _is_flash_opacity_anim(anim):
    if not anim or anim.get("attr") != "opacity":
        return False
    vals = anim.get("values") or []
    return len(vals) >= 3 and min(vals) == 0 and max(vals) >= 0.8


def _fmt_num(v):
    text = f"{v:.2f}".rstrip("0").rstrip(".")
    return text if text not in ("-0", "") else "0"


def _bake_node(node, time_sec, ensure_peak_flash):
    kind = node["k"]
    if kind == "g":
        op = node.get("op", 1.0)
        transform = node.get("transform")
        anim = node.get("anim")
        if anim:
            attr = anim["attr"]
            if attr == "opacity":
                sampled = max(anim["values"]) if (_is_flash_opacity_anim(anim) and ensure_peak_flash) else eval_anim(anim, time_sec)
                op = max(0.0, min(1.0, op * float(sampled)))
            elif attr == "translate":
                dx, dy = eval_anim(anim, time_sec)
                t_str = f"translate({_fmt_num(dx)} {_fmt_num(dy)})"
                transform = f"{transform} {t_str}" if transform else t_str
            elif attr == "rotate":
                deg = float(eval_anim(anim, time_sec))
                cx, cy = anim["center"]
                r_str = f"rotate({_fmt_num(deg)} {_fmt_num(cx)} {_fmt_num(cy)})"
                transform = f"{transform} {r_str}" if transform else r_str
        return {
            "k": "g",
            "op": op,
            "transform": transform,
            "anim": None,
            "deco_id": node.get("deco_id"),
            "kids": [_bake_node(kid, time_sec, ensure_peak_flash) for kid in node["kids"]],
        }

    if kind == "text" and node.get("anim"):
        copied = dict(node)
        anim = node["anim"]
        if anim.get("attr") == "fill":
            copied["fill"] = eval_anim(anim, time_sec)
        copied["anim"] = None
        return copied

    return copy.deepcopy(node)


def bake_scene_for_snapshot(scene, capture_time_sec=2.4, ensure_peak_flash=True):
    """Freeze all live animations at a visual peak frame (including lightning/flash)."""
    snapshot = Scene(scene.preset, scene.theme, animated=False, title=scene.title, description=scene.description)
    snapshot.nodes = [_bake_node(node, capture_time_sec, ensure_peak_flash) for node in scene.nodes]
    return snapshot


class Scene:
    """A tree of primitives plus the view it should be rendered through."""

    def __init__(self, preset, theme, animated=True, title="", description=""):
        self.preset = preset
        self.theme = theme
        self.animated = animated
        self.title = title
        self.description = description
        self.vx0, self.vy0, self.vw, self.vh = view_box(preset)
        self.nodes = []
        self._stack = [self.nodes]
        self.embedded_fonts = []

    @property
    def vx1(self):
        return self.vx0 + self.vw

    @property
    def vy1(self):
        return self.vy0 + self.vh

    @property
    def ground_bottom(self):
        return self.vy1 + 40.0

    def sky_color(self, y):
        return blend_colors(self.theme["top"], self.theme["bottom"], (y - self.vy0) / self.vh)

    def _add(self, node):
        self._stack[-1].append(node)
        return node

    def grad(self, x, y, w, h, c1, c2):
        return self._add({"k": "grad", "x": x, "y": y, "w": w, "h": h, "c1": c1, "c2": c2})

    def poly(self, pts, fill=None, stroke=None, sw=1.0, op=1.0):
        return self._add({"k": "poly", "pts": [(float(x), float(y)) for x, y in pts],
                          "fill": fill, "stroke": stroke, "sw": sw, "op": op})

    def line(self, pts, stroke, sw=1.0, op=1.0):
        return self._add({"k": "line", "pts": [(float(x), float(y)) for x, y in pts],
                          "stroke": stroke, "sw": sw, "op": op})

    def rect(self, x, y, w, h, fill=None, stroke=None, sw=1.0, op=1.0, r=0.0, crisp=False):
        return self._add({"k": "rect", "x": x, "y": y, "w": w, "h": h, "fill": fill,
                          "stroke": stroke, "sw": sw, "op": op, "r": r, "crisp": crisp})

    def ell(self, cx, cy, rx, ry, fill=None, stroke=None, sw=1.0, op=1.0):
        return self._add({"k": "ell", "cx": cx, "cy": cy, "rx": rx, "ry": ry,
                          "fill": fill, "stroke": stroke, "sw": sw, "op": op})

    def oval(self, x1, y1, x2, y2, fill=None, op=1.0, stroke=None, sw=1.0):
        return self.ell((x1 + x2) / 2, (y1 + y2) / 2, (x2 - x1) / 2, (y2 - y1) / 2,
                        fill, stroke, sw, op)

    def text(self, x, y, value, size, fill, family="sans", stroke=None, sw=0.0,
             anim=None, anchor="middle", tracking=0.0, glow=False):
        node = {"k": "text", "x": x, "y": y, "t": value, "size": size, "fill": fill,
                "fam": family, "stroke": stroke, "sw": sw, "anchor": anchor,
                "tracking": tracking, "glow": glow,
                "anim": anim if self.animated else None}
        return self._add(node)

    @contextmanager
    def group(self, anim=None, op=1.0, anim_only=False, transform=None, deco_id=None):
        node = {
            "k": "g",
            "kids": [],
            "anim": anim if self.animated else None,
            "op": op,
            "transform": transform,
            "deco_id": deco_id,
        }
        if not (anim_only and not self.animated):
            self._add(node)
        self._stack.append(node["kids"])
        try:
            yield node
        finally:
            self._stack.pop()

    def ground_polygon(self, ridge, fill):
        first, last = ridge[0], ridge[-1]
        pts = [(self.vx0 - 30, first[1])] + list(ridge) + [
            (self.vx1 + 30, last[1]), (self.vx1 + 30, self.ground_bottom),
            (self.vx0 - 30, self.ground_bottom)]
        return self.poly(pts, fill)

    def fence(self, color, y_top=700.0):
        x_start = int(self.vx0 // 32) * 32 - 28
        self.rect(self.vx0 - 30, y_top + 16, self.vw + 60, 8, color)
        self.rect(self.vx0 - 30, y_top + 58, self.vw + 60, 8, color)
        bottom = self.ground_bottom
        x = x_start + 4
        while x < self.vx1 + 30:
            self.poly([(x, bottom), (x, y_top), (x + 5, y_top - 14), (x + 10, y_top),
                       (x + 10, bottom)], color)
            x += 32

    def mist(self, bands, color, op):
        for x, y, w, h in bands:
            left = self.vx0 - 40 if x <= 0 else x
            right = self.vx1 + 40 if x + w >= CARD_W else x + w
            self.oval(left, y, right, y + h, color, op)
