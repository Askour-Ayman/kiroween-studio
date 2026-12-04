"""Reusable art: Kiro's ghost mascot, placeable decorations, and props."""
import math

from scene import a_flicker, a_float, a_sway

DECOR_KINDS = ("pumpkin", "bat", "ghost", "skull", "candle", "spider", "cauldron")
DECOR_LABELS = {
    "pumpkin": "+ Pumpkin",
    "bat": "+ Bat",
    "ghost": "+ Ghost",
    "skull": "+ Skull",
    "candle": "+ Candle",
    "spider": "+ Spider",
    "cauldron": "+ Cauldron",
}
DECOR_EXTENTS = {
    "pumpkin": (32, 27),
    "bat": (30, 22),
    "ghost": (22, 30),
    "skull": (21, 24),
    "candle": (14, 31),
    "spider": (17, 17),
    "cauldron": (32, 30),
}
DECOR_SPAWN = {
    "pumpkin": (300, 605),
    "bat": (300, 205),
    "ghost": (300, 540),
    "skull": (300, 585),
    "candle": (300, 600),
    "spider": (300, 150),
    "cauldron": (300, 595),
}

BONE = "#EFE7D2"
INK = "#160B24"


def decoration_extents(kind, scale):
    ex, ey = DECOR_EXTENTS.get(kind, (30, 25))
    return ex * scale, ey * scale


def _phase(x, y):
    return (abs(int(x * 7 + y * 13)) % 30) / 10.0


def draw_decoration(b, kind, x, y, s, theme, deco_id=None):
    fn = _DRAWERS.get(kind)
    if not fn:
        return
    if deco_id:
        with b.group(deco_id=deco_id):
            fn(b, x, y, s, theme)
    else:
        fn(b, x, y, s, theme)


def pumpkin(b, x, y, s, theme):
    body = theme.get("pumpkin_color", theme["accent"])
    b.ell(x, y + 2 * s, 34 * s, 22 * s, theme.get("pumpkin_glow", "#FFB347"), op=0.13)
    b.ell(x, y, 25 * s, 16 * s, body, "#1A0B12", max(1.0, s))
    for off in (-11, 0, 11):
        pts = []
        for ang in range(70, 291, 10):
            r = math.radians(ang)
            pts.append((x + (off + 12 * math.cos(r)) * s, y - 16 * math.sin(r) * s))
        b.line(pts, "#9E3D13", 1.8 * s)

    def sc(pairs):
        return [(x + dx * s, y + dy * s) for dx, dy in pairs]

    b.poly(sc([(-4, -16), (-2, -25), (5, -25), (5, -16)]), "#416333")
    for feature in (
        [(-11, -2), (-7, -8), (-3, -2)],
        [(3, -2), (7, -8), (11, -2)],
        [(-13, 4), (-7, 9), (-3, 6), (0, 9), (3, 6), (7, 9), (13, 4), (8, 11), (-8, 11)],
    ):
        b.poly(sc(feature), "#FFF1A8")


def bat(b, x, y, s, theme):
    style = theme.get("bat_style", "bat")
    {"bat": _bat_shape, "spider": _hanging_spider, "crow": _crow, "wisp": _wisp}.get(
        style, _bat_shape)(b, x, y, s, theme)


def _bat_shape(b, x, y, s, theme):
    offsets = [(-27, -10), (-15, -7), (-7, -15), (0, -8), (7, -15), (15, -7),
               (27, -10), (22, 5), (10, 1), (0, 12), (-10, 1), (-22, 5)]
    with b.group(anim=a_float(4, 3.2 + _phase(x, y) / 6, _phase(x, y), dx=3)):
        b.poly([(x + dx * s, y + dy * s) for dx, dy in offsets], theme.get("bat_color", "#09070E"))
        for ex in (-3, 3):
            b.ell(x + ex * s, y - 2 * s, 0.9 * s, 0.9 * s, theme.get("bat_eye", "#FF4D4D"))


def _hanging_spider(b, x, y, s, theme):
    b.line([(x, y - 18 * s), (x, y - 5 * s)], "#6E2832", max(1.0, s))
    b.ell(x, y, 5 * s, 5 * s, "#181016", "#A13A46", max(1.0, s))
    for dx, dy in ((-9, -5), (9, -5), (-9, 5), (9, 5)):
        b.line([(x, y), (x + dx * s, y + dy * s)], "#181016", max(1.0, s))


def _crow(b, x, y, s, theme):
    def px(dx):
        return x + dx * s

    def py(dy):
        return y + dy * s

    with b.group(anim=a_float(2.5, 4.0, _phase(x, y))):
        b.ell(px(-1), py(-1.5), 11 * s, 6.5 * s, "#0D0912", "#493A49")
        b.ell(px(10), py(-8), 6 * s, 6 * s, "#0D0912")
        b.poly([(px(15), py(-10)), (px(23), py(-7)), (px(15), py(-5))], "#A85B32")
        b.poly([(px(-10), py(-2)), (px(-22), py(3)), (px(-10), py(5))], "#0D0912")
        b.line([(px(-3), py(4)), (px(-3), py(10))], "#8C583A", max(1.0, s))
        b.line([(px(5), py(4)), (px(5), py(10))], "#8C583A", max(1.0, s))


def crow(b, x, y, s):
    _crow(b, x, y, s, {})


def _wisp(b, x, y, s, theme):
    with b.group(anim=a_float(6, 3.6, _phase(x, y), dx=3)):
        b.ell(x, y, 16 * s, 16 * s, theme["accent"], op=0.25)
        b.ell(x, y, 10 * s, 10 * s, theme["accent"], op=0.5)
        b.ell(x, y, 5 * s, 5 * s, "#E8FFF0")


def ghost_body(b, x, y, s, tint, glow=True, blush=True):
    if glow:
        b.ell(x, y, 31 * s, 35 * s, tint, op=0.10)
    dome = []
    for ang in range(180, -1, -15):
        r = math.radians(ang)
        dome.append((18 * math.cos(r), -4 - 18 * math.sin(r)))
    hem = [(18, 20), (13.5, 15), (9, 21), (4.5, 15), (0, 21), (-4.5, 15), (-9, 21), (-13.5, 15), (-18, 20)]
    pts = [(x + px * s, y + py * s) for px, py in dome + hem]
    b.ell(x - 20 * s, y + 6 * s, 4.5 * s, 6.5 * s, tint, op=0.93)
    b.ell(x + 20 * s, y + 6 * s, 4.5 * s, 6.5 * s, tint, op=0.93)
    b.poly(pts, tint, op=0.94)
    for ex in (-6, 6):
        b.ell(x + ex * s, y - 6 * s, 2.6 * s, 3.5 * s, INK)
        b.ell(x + (ex + 0.8) * s, y - 7.2 * s, 0.8 * s, 1.0 * s, "#FFFFFF")
    b.ell(x, y + 2 * s, 2.2 * s, 2.8 * s, INK)
    if blush:
        b.ell(x - 11 * s, y + 0.5 * s, 3.2 * s, 2 * s, "#FF8FB1", op=0.4)
        b.ell(x + 11 * s, y + 0.5 * s, 3.2 * s, 2 * s, "#FF8FB1", op=0.4)


def _accessory(b, name, x, y, s, theme):
    acc = theme["accent"]

    def P(pairs):
        return [(x + dx * s, y + dy * s) for dx, dy in pairs]

    if name == "witch_hat":
        b.ell(x, y - 21 * s, 24 * s, 4.5 * s, "#1E1030")
        b.poly(P([(-12, -22), (-3, -44), (4, -50), (9, -46), (12, -22)]), "#2A1646")
        b.rect(x - 11.5 * s, y - 29 * s, 23 * s, 4.5 * s, acc)
    elif name == "straw_hat":
        b.ell(x, y - 21 * s, 25 * s, 5 * s, "#C99436")
        b.poly(P([(-13, -22), (-11, -32), (11, -32), (13, -22)]), "#E6B85C")
        b.rect(x - 12.5 * s, y - 26 * s, 25 * s, 3.5 * s, "#9A3B22")
    elif name == "bolts":
        b.poly(P([(-17, -18), (17, -18), (16, -26), (-16, -26)]), "#1B2A3A")
        b.line(P([(-9, -18), (-5, -14), (-1, -19), (3, -14), (8, -18)]), "#1B2A3A", 1.6 * s)
        for sx in (-1, 1):
            b.rect(x + (sx * 21 - 3) * s, y + 1 * s, 6 * s, 3 * s, "#8C97A6")
            b.rect(x + (sx * 24 - 1) * s, y - 1 * s, 2 * s, 7 * s, "#C7D0DB")
    elif name == "marigold":
        for i in range(5):
            ang = math.radians(200 + i * 35)
            fx, fy = x + 17 * math.cos(ang) * s, y - 4 * s + 20 * math.sin(ang) * s
            b.ell(fx, fy, 5 * s, 5 * s, "#FFB000", "#E07B00", 0.6)
            b.ell(fx, fy, 1.8 * s, 1.8 * s, "#B34700")
    elif name == "party_hat":
        b.poly(P([(-9, -20), (0, -47), (9, -20)]), "#E63946")
        b.line(P([(-6, -28), (6, -32)]), "#FFFFFF", 2.2 * s)
        b.line(P([(-3.5, -38), (3.5, -41)]), "#FFFFFF", 2.2 * s)
        b.ell(x, y - 48 * s, 3.4 * s, 3.4 * s, "#FFD23F")
    elif name == "masquerade_mask":
        # Feather plume rising from the left wing
        b.poly(P([(-13, -10), (-22, -26), (-15, -24), (-10, -11)]), "#B91C4A")
        b.poly(P([(-11, -11), (-16, -29), (-9, -23), (-7, -10)]), "#F4C95D")
        # Ornate Venetian mask across the eyes
        b.poly(
            P([
                (-16, -9), (-9, -12), (0, -9), (9, -12), (16, -9),
                (14, -2), (6, -1), (0, -4), (-6, -1), (-14, -2),
            ]),
            "#23091B",
            "#F4C95D",
            1.3 * s,
        )
        # Eye cutouts showing glowing eyes underneath
        for ex in (-6.5, 6.5):
            b.ell(x + ex * s, y - 6 * s, 3.4 * s, 2.3 * s, "#FFFDF8", "#F4C95D", 0.7 * s)
            b.ell(x + ex * s, y - 6 * s, 1.6 * s, 1.9 * s, INK)
        # Center ruby jewel
        b.poly(P([(0, -10.5), (2.2, -7.5), (0, -4.5), (-2.2, -7.5)]), "#E11D48", "#FFF3CE", 0.5 * s)
    elif name == "horns":
        b.poly(P([(-13, -19), (-10, -32), (-5, -21)]), "#B3122B")
        b.poly(P([(13, -19), (10, -32), (5, -21)]), "#B3122B")


def ghost(b, x, y, s, theme):
    with b.group(anim=a_float(5, 4.2 + _phase(x, y) / 5, _phase(x, y))):
        ghost_body(b, x, y, s, theme["ghost_tint"])


def mascot(b, theme):
    """Kiro's ghost -- the recurring character shown on every theme."""
    mx, my, ms, accessory = theme["mascot"]
    with b.group(anim=a_float(6, 4.6, 0.8)):
        ghost_body(b, mx, my, ms, theme["ghost_tint"])
        if accessory:
            _accessory(b, accessory, mx, my, ms, theme)


def skull(b, x, y, s, theme):
    sugar = theme.get("skull_style") == "sugar"
    bone = "#FFF8E7" if sugar else BONE
    outline = "#2A1A38" if sugar else theme["shadow"]

    def P(pairs):
        return [(x + dx * s, y + dy * s) for dx, dy in pairs]

    b.ell(x, y, 26 * s, 28 * s, theme["accent"], op=0.10)
    b.poly(P([(-11, 6), (11, 6), (10.5, 19), (-10.5, 19)]), bone, outline, 0.8 * s)
    b.ell(x, y - 4 * s, 18 * s, 16.5 * s, bone, outline, 0.8 * s)
    for tx in (-5, 0, 5):
        b.line(P([(tx, 12), (tx, 19)]), outline, 0.9 * s)
    b.line(P([(-10, 14), (10, 14)]), outline, 0.7 * s)
    if sugar:
        for ex in (-7, 7):
            for k in range(8):
                ang = math.radians(k * 45)
                b.ell(x + (ex + 7.2 * math.cos(ang)) * s, y + (-3 + 7.2 * math.sin(ang)) * s,
                      1.9 * s, 1.9 * s, ("#FF6FB5", "#FFB000")[k % 2])
        b.ell(x, y - 13 * s, 3 * s, 3 * s, "#FFB000", "#E07B00", 0.6)
        for dx, c in ((-10, "#4FC3F7"), (10, "#FF6FB5")):
            b.ell(x + dx * s, y + 5 * s, 1.6 * s, 1.6 * s, c)
        b.line(P([(-14, 9), (-9, 11)]), "#FF6FB5", 1.0 * s)
        b.line(P([(14, 9), (9, 11)]), "#4FC3F7", 1.0 * s)
    for ex in (-7, 7):
        b.ell(x + ex * s, y - 3 * s, 4.8 * s, 5.8 * s, INK)
        b.ell(x + ex * s, y - 3 * s, 1.5 * s, 1.5 * s, theme["accent"], op=0.9)
    b.poly(P([(0, 2), (-2.6, 9), (2.6, 9)]), INK)


def candle(b, x, y, s, theme=None):
    def P(pairs):
        return [(x + dx * s, y + dy * s) for dx, dy in pairs]

    ph = _phase(x, y)
    with b.group(anim=a_flicker(1.7, ph, 0.55)):
        b.ell(x, y - 14 * s, 20 * s, 26 * s, "#FFB347", op=0.16)
    b.ell(x, y + 26 * s, 14 * s, 4 * s, "#3A2A1C")
    b.rect(x - 6 * s, y - 5 * s, 12 * s, 30 * s, "#F4EBD2", "#B5A98A", 0.7 * s)
    b.poly(P([(-6, -5), (6, -5), (6, 1), (4, 6), (3, 0), (1, 9), (-1, 1), (-3, 4), (-6, 0)]), "#FFFAEA")
    b.line(P([(0, -5), (0, -10)]), "#2A1E18", 1.4 * s)
    with b.group(anim=a_flicker(1.3, ph + 0.4, 0.7)):
        b.poly(P([(0, -31), (-5, -21), (-4, -13), (0, -10), (4, -13), (5, -21)]), "#FF9F1C")
        b.poly(P([(0, -24), (-2.4, -18), (0, -12), (2.4, -18)]), "#FFE08A")


def spider(b, x, y, s, theme):
    top = b.vy0 - 6
    with b.group(anim=a_sway(2.2, x, top, 4.4, _phase(x, y))):
        b.line([(x, top), (x, y - 8 * s)], "#CFC3DD", max(0.8, 0.8 * s), op=0.65)
        body, edge = "#171021", theme["accent"]
        for side in (-1, 1):
            for kx, ky, ex, ey in ((-8, -8, -17, -3), (-10, -3, -19, 4),
                                   (-10, 2, -18, 11), (-7, 6, -13, 16)):
                b.line([(x + side * 3 * s, y + (ky + 3) * s), (x + side * -kx * s, y + (ky - 5) * s),
                        (x + side * -ex * s, y + ey * s)], body, 1.5 * s)
        b.ell(x, y + 3 * s, 7 * s, 8.5 * s, body, edge, 0.8 * s)
        b.ell(x, y - 6 * s, 4.6 * s, 4.4 * s, body, edge, 0.8 * s)
        b.poly([(x - 2 * s, y + 1 * s), (x + 2 * s, y + 1 * s), (x, y + 4 * s), (x + 2 * s, y + 8 * s),
                (x - 2 * s, y + 8 * s), (x, y + 4 * s)], "#D62839")
        for ex in (-1.8, 1.8):
            b.ell(x + ex * s, y - 7 * s, 1.1 * s, 1.3 * s, "#FFFFFF")


def cauldron(b, x, y, s, theme):
    brew = theme.get("brew", "#7CFF6B")

    def P(pairs):
        return [(x + dx * s, y + dy * s) for dx, dy in pairs]

    ph = _phase(x, y)
    for fx in (-12, 0, 12):
        with b.group(anim=a_flicker(0.9 + abs(fx) / 40, ph + fx / 10, 0.6)):
            b.poly(P([(fx, 17), (fx - 5, 28), (fx + 1, 24), (fx + 5, 28)]), "#FF8A1F")
    for lx in (-18, 18):
        b.poly(P([(lx - 4, 18), (lx + 4, 18), (lx + 2, 28), (lx - 2, 28)]), "#15151B")
    b.ell(x, y + 4 * s, 27 * s, 21 * s, "#1B1B22", "#3C3C48", 1.2 * s)
    b.ell(x, y - 12 * s, 24 * s, 6.5 * s, "#2B2B35", "#4A4A58", 1.0 * s)
    b.ell(x, y - 12 * s, 20 * s, 4.6 * s, brew)
    for hx in (-1, 1):
        b.ell(x + hx * 28 * s, y - 4 * s, 4 * s, 4 * s, None, "#3C3C48", 1.6 * s)
    for k, (bx, by, br) in enumerate(((-8, -17, 3.6), (4, -22, 2.8), (10, -16, 2.2))):
        with b.group(anim=a_float(5, 2.4 + k * 0.5, ph + k * 0.7)):
            b.ell(x + bx * s, y + by * s, br * s, br * s, brew, "#E8FFF0", 0.6, 0.9)


_DRAWERS = {
    "pumpkin": pumpkin,
    "bat": bat,
    "ghost": ghost,
    "skull": skull,
    "candle": candle,
    "spider": spider,
    "cauldron": cauldron,
}


def cobweb(b, ox, oy, mirrored, color="#D8C5E5", op=0.5):
    offsets = [(0, 116), (36, 112), (75, 96), (108, 72), (116, 36), (112, 0)]
    sgn = -1 if mirrored else 1
    for dx, dy in offsets:
        b.line([(ox, oy), (ox + sgn * dx, oy + dy)], color, 1.0, op)
    for frac in (0.22, 0.44, 0.66, 0.88):
        ring = [(ox + sgn * dx * frac, oy + dy * frac) for dx, dy in offsets]
        b.line(ring, color, 1.0, op)
