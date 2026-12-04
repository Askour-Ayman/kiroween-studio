"""Theme palettes and bespoke scenery generators for Kiroween Studio."""
import math
import random

from scene import a_flash, a_flicker, a_float, a_spin, a_sway, a_twinkle
import sprites

DEFAULT_DECORATIONS = {
    "pumpkin_left": {"kind": "pumpkin", "x": 115.0, "y": 636.0, "scale": 1.0},
    "pumpkin_right": {"kind": "pumpkin", "x": 436.0, "y": 636.0, "scale": 1.0},
    "bat_left": {"kind": "bat", "x": 86.0, "y": 196.0, "scale": 1.0},
    "bat_right": {"kind": "bat", "x": 520.0, "y": 214.0, "scale": 1.0},
}
QR_BOX_BOUNDS = (478.0, 662.0, 580.0, 774.0)

_RIDGE_BACK = [(0, 565), (90, 488), (160, 555), (255, 474), (343, 560), (433, 490), (600, 570)]
_RIDGE_FRONT = [(0, 625), (103, 570), (185, 628), (303, 547), (407, 635), (505, 565), (600, 620)]


def midnight_scenery(b):
    sil = "#09070E"
    trim = "#1B1028"

    # Gnarled haunted oak trees framing the manor
    for bx, d in ((42, 1), (558, -1)):
        b.poly(
            [
                (bx - 16, 680), (bx - 11, 560), (bx - 40 * d, 488), (bx - 32 * d, 482),
                (bx - 6, 536), (bx + 12 * d, 452), (bx + 54 * d, 424), (bx + 59 * d, 430),
                (bx + 22 * d, 468), (bx + 68 * d, 476), (bx + 66 * d, 484), (bx + 14 * d, 496),
                (bx + 14, 565), (bx + 20, 680),
            ],
            "#07050C",
        )

    # Swaying lantern hanging from the right oak limb (keeps left mascot clear)
    with b.group(anim=a_sway(3.2, 504, 430, 4.6, 0.3)):
        b.line([(504, 430), (504, 454)], "#8C6F52", 1.2)
        b.rect(499, 454, 10, 14, "#1C1024", "#FF9F1C", 1.0, r=2)
        b.ell(504, 461, 14, 14, "#FFB347", op=0.24)
        b.ell(504, 461, 3.2, 4.2, "#FFE680")

    # Crooked brick chimneys & drifting smoke
    for cx, cy in ((226, 404), (362, 408)):
        b.rect(cx, cy, 16, 42, sil)
        b.rect(cx - 3, cy - 4, 22, 5, trim)
        for k in range(3):
            with b.group(anim=a_float(6, 3.6 + k * 0.6, k * 0.8, dx=5)):
                b.ell(cx + 8 + k * 6, cy - 12 - k * 10, 8 + k * 3, 5 + k * 1.5, "#B8AFC5", op=0.14)

    # Victorian Haunted Manor main silhouette
    b.rect(176, 480, 248, 188, sil)
    b.poly([(156, 486), (300, 408), (444, 486)], sil, trim, 1.2)
    b.line([(272, 426), (328, 426)], "#2C183D", 1.6)

    # Left & right turrets with pointed spires
    b.rect(198, 444, 52, 60, sil)
    b.poly([(190, 446), (224, 402), (258, 446)], sil, trim, 1.0)
    b.line([(224, 402), (224, 392)], trim, 1.6)
    b.rect(350, 448, 52, 56, sil)
    b.poly([(342, 450), (376, 404), (410, 450)], sil, trim, 1.0)
    b.line([(376, 404), (376, 394)], trim, 1.6)

    # Central arched dormer
    b.poly([(276, 484), (276, 454), (300, 434), (324, 454), (324, 484)], "#140A1E", trim, 1.2)

    # Portico & arched double oak door
    b.poly([(268, 540), (300, 520), (332, 540)], "#140A1E", trim, 1.2)
    b.rect(276, 540, 48, 128, "#1B0E18", "#351B3E", 1.0)
    b.line([(300, 540), (300, 668)], "#0D0610", 2.0)
    for lx, ly in ((270, 558), (330, 558)):
        with b.group(anim=a_flicker(1.9, lx / 100.0, 0.65)):
            b.ell(lx, ly, 11, 11, "#FFB347", op=0.25)
            b.rect(lx - 3, ly - 4, 6, 8, "#FFE680")

    # Tall gothic mullioned windows with warm exterior halos
    win_coords = (
        (212, 466, 24, 32), (364, 468, 24, 32),
        (206, 524, 26, 40), (368, 524, 26, 40),
        (206, 586, 26, 40), (368, 586, 26, 40),
        (291, 454, 18, 24),
    )
    for i, (x, y, w, h) in enumerate(win_coords):
        with b.group(anim=a_flicker(2.2 + i * 0.3, i * 0.55, 0.58)):
            b.ell(x + w / 2, y + h / 2, w * 0.9, h * 0.8, "#FFB347", op=0.14)
            b.poly([(x, y + h), (x, y + 9), (x + w / 2, y), (x + w, y + 9), (x + w, y + h)], "#FFB347")
        b.line([(x + w / 2, y), (x + w / 2, y + h)], "#291321", 1.8)
        b.line([(x, y + h * 0.52), (x + w, y + h * 0.52)], "#291321", 1.8)

    # Shrubs & peeking eyes
    for pts in (
        [(0, 675), (22, 646), (49, 670), (77, 640), (116, 675)],
        [(484, 679), (518, 644), (546, 671), (575, 641), (600, 674)],
    ):
        b.poly(pts + [(pts[-1][0], 800), (pts[0][0], 800)], "#08070D")
    for x, y in ((35, 641), (63, 651), (535, 644), (565, 650)):
        b.oval(x - 5, y - 2, x + 5, y + 2, "#FFE66D")
        b.oval(x - 1, y - 2, x + 1, y + 2, "#17110D")

    # Drifting amber fireflies
    rnd = random.Random(42)
    for _ in range(12):
        fx = 60 + rnd.random() * 480
        fy = 450 + rnd.random() * 200
        with b.group(anim=a_float(7, 3.2 + rnd.random() * 2, rnd.random() * 3, dx=5)):
            b.ell(fx, fy, 5, 5, "#FFD166", op=0.25)
            b.ell(fx, fy, 2, 2, "#FFF3B0")

    b.mist(((0, 682, 600, 45), (34, 665, 500, 48), (108, 701, 420, 42), (0, 730, 600, 50)), "#B8AFC5", 0.28)
    b.fence("#0A0710")


def blood_scenery(b):
    sil = "#10070D"
    rim = "#4A1522"

    # Ruined gothic abbey & crypt skyline
    b.ground_polygon(
        [
            (0, 566), (36, 566), (36, 540), (54, 566), (88, 566), (88, 514), (108, 476),
            (128, 514), (128, 566), (174, 566), (174, 530), (196, 548), (218, 516), (242, 566),
            (274, 566), (274, 466), (300, 422), (326, 466), (326, 566), (362, 566), (362, 524),
            (388, 548), (412, 518), (432, 566), (472, 566), (472, 512), (492, 476), (512, 512),
            (512, 566), (556, 566), (556, 538), (576, 564), (600, 564),
        ],
        sil,
    )

    # Glowing crimson cathedral rose window
    with b.group(anim=a_flicker(2.8, 0.4, 0.6)):
        b.ell(300, 492, 22, 22, "#991B2E", op=0.3)
        b.ell(300, 492, 13, 13, "#E11D48", "#FF6B73", 1.0, op=0.78)
    b.line([(287, 492), (313, 492)], sil, 1.8)
    b.line([(300, 479), (300, 505)], sil, 1.8)
    b.line([(291, 483), (309, 501)], sil, 1.3)
    b.line([(309, 483), (291, 501)], sil, 1.3)

    # Gnarled dead cypress trees
    for tx, d in ((42, 1), (558, -1)):
        b.poly(
            [
                (tx - 12, 675), (tx - 7, 540), (tx - 32 * d, 478), (tx - 24 * d, 474),
                (tx - 2, 518), (tx + 28 * d, 456), (tx + 36 * d, 462), (tx + 8, 534),
                (tx + 14, 675),
            ],
            "#0A0307",
        )

    # Ornate wrought-iron cemetery gate archway
    for px in (246, 354):
        b.rect(px - 9, 558, 18, 112, "#190812", rim, 1.0)
        b.poly([(px - 12, 558), (px, 542), (px + 12, 558)], "#220B18", rim, 1.0)
        with b.group(anim=a_flicker(1.4 + (px % 5) * 0.2, px / 120.0, 0.6)):
            b.ell(px, 532, 14, 14, "#FF4D5A", op=0.25)
            b.poly([(px, 520), (px - 5, 534), (px, 538), (px + 5, 534)], "#FF6B73")
            b.poly([(px, 526), (px - 2.5, 535), (px + 2.5, 535)], "#FFD399")
    arch_pts = [(300 + 54 * math.cos(math.radians(a)), 558 - 34 * math.sin(math.radians(a)))
                for a in range(180, -1, -15)]
    b.line(arch_pts, "#2A0C1B", 3.5)
    b.line([(x, y - 6) for x, y in arch_pts], "#4B1728", 1.5)

    # Celtic crosses & engraved headstones (clear of foreground pumpkins)
    for x, base, sc in ((48, 662, 1.0), (198, 666, 1.05), (392, 656, 0.92), (520, 668, 1.05), (568, 652, 0.88)):
        b.line([(x, base), (x, base - 34 * sc)], "#B7A58D", 3.2 * sc)
        b.line([(x - 11 * sc, base - 23 * sc), (x + 11 * sc, base - 23 * sc)], "#B7A58D", 3.0 * sc)
        b.ell(x, base - 23 * sc, 7 * sc, 7 * sc, None, "#94806A", 1.6 * sc)
        b.poly([(x, base - 36 * sc), (x - 5 * sc, base - 28 * sc), (x + 5 * sc, base - 28 * sc)], "#B7A58D")

    for hx, hy, hw, hh in ((158, 666, 26, 36), (300, 668, 28, 40), (478, 664, 24, 34)):
        b.poly(
            [(hx - hw / 2, hy), (hx - hw / 2, hy - hh + 10), (hx, hy - hh),
             (hx + hw / 2, hy - hh + 10), (hx + hw / 2, hy)],
            "#230D18",
            "#7A4E59",
            1.1,
        )
        b.line([(hx - 6, hy - hh + 14), (hx + 6, hy - hh + 14)], "#8C5D68", 1.2)
        b.line([(hx - 5, hy - hh + 20), (hx + 5, hy - hh + 20)], "#8C5D68", 1.0)

    # Hanging spiders on crimson silk
    top = b.vy0 - 4
    for i, (x, drop) in enumerate(((68, 62), (188, 48), (324, 56), (452, 50), (544, 66))):
        with b.group(anim=a_sway(2.8, x, top, 3.8 + i * 0.4, i * 0.7)):
            b.line([(x, top), (x, drop)], "#7E2E3A", 1.1)
            b.oval(x - 6.5, drop - 6.5, x + 6.5, drop + 6.5, "#181016", 1.0, "#A13A46", 0.9)
            for dx, dy in ((-11, -6), (11, -6), (-12, 0), (12, 0), (-10, 6), (10, 6)):
                b.line([(x, drop), (x + dx, drop + dy)], "#181016", 1.2)

    # Rising crimson embers
    rnd = random.Random(19)
    for _ in range(14):
        ex = 40 + rnd.random() * 520
        ey = 460 + rnd.random() * 200
        with b.group(anim=a_float(10, 3.4 + rnd.random() * 2, rnd.random() * 4, dx=4)):
            b.ell(ex, ey, 3.5, 3.5, "#FF4D5A", op=0.28)
            b.ell(ex, ey, 1.5, 1.5, "#FFB3B8")

    b.mist(((0, 666, 600, 44), (40, 690, 520, 44)), "#A8323B", 0.16)
    b.fence("#17080F")


def harvest_scenery(b):
    sil = "#160D09"
    wood = "#3A2012"

    # Rustic wooden farm windmill (clear of straw-hat mascot at x=524)
    hub = (446.0, 448.0)
    b.poly([(432, 658), (442, 448), (450, 448), (460, 658)], "#1E100A", wood, 1.2)
    b.line([(435, 610), (457, 610)], wood, 2.0)
    b.line([(438, 548), (454, 548)], wood, 2.0)
    with b.group(anim=a_spin(hub[0], hub[1], 36)):
        for k in range(8):
            a = math.radians(k * 45)
            x1 = hub[0] + 36 * math.cos(a)
            y1 = hub[1] + 36 * math.sin(a)
            b.line([hub, (x1, y1)], "#5C351A", 1.8)
            b.poly(
                [
                    (hub[0] + 14 * math.cos(a), hub[1] + 14 * math.sin(a)),
                    (x1, y1),
                    (hub[0] + 33 * math.cos(a + 0.17), hub[1] + 33 * math.sin(a + 0.17)),
                ],
                "#8C5228",
                op=0.88,
            )
    b.ell(hub[0], hub[1], 4.2, 4.2, "#D99B4E", sil, 1.0)

    # Gambrel-roofed Harvest Barn + cupola
    b.rect(187, 488, 226, 180, sil, "#2E190F", 1.2)
    b.poly([(165, 492), (202, 444), (300, 416), (398, 444), (435, 492)], sil, "#452313", 1.4)
    b.rect(286, 398, 28, 22, sil, "#452313", 1.0)
    b.poly([(280, 400), (300, 386), (320, 400)], sil)
    for x in range(202, 405, 22):
        b.line([(x, 492), (x, 668)], "#22130C", 1.0, 0.75)

    with b.group(anim=a_flicker(2.4, 0.3, 0.68)):
        b.rect(282, 452, 36, 34, "#FFB347")
        b.ell(300, 469, 32, 26, "#FFB347", op=0.18)
        b.rect(218, 522, 32, 38, "#E8872C")
        b.rect(350, 522, 32, 38, "#E8872C")

    for wx, wy, ww, wh in ((282, 452, 36, 34), (218, 522, 32, 38), (350, 522, 32, 38)):
        b.line([(wx, wy), (wx + ww, wy + wh)], wood, 2.0)
        b.line([(wx + ww, wy), (wx, wy + wh)], wood, 2.0)
        b.rect(wx, wy, ww, wh, None, wood, 2.0)

    b.rect(270, 548, 60, 120, "#24120B", "#4C2B16", 2.0)
    b.line([(300, 548), (300, 668)], "#120905", 2.2)
    b.line([(270, 548), (300, 668)], "#4C2B16", 2.0)
    b.line([(300, 548), (270, 668)], "#4C2B16", 2.0)
    b.line([(300, 548), (330, 668)], "#4C2B16", 2.0)
    b.line([(330, 548), (300, 668)], "#4C2B16", 2.0)

    # Warm harvest string lights draped across barn eaves
    string_pts = [(172, 494), (214, 504), (257, 508), (300, 502), (343, 508), (386, 504), (428, 494)]
    b.line(string_pts, "#3A2012", 1.5)
    for i, (lx, ly) in enumerate(string_pts):
        with b.group(anim=a_twinkle(1.4 + (i % 3) * 0.3, i * 0.25, 0.35)):
            b.ell(lx, ly + 4, 6, 6, "#FFD97D", op=0.25)
            b.ell(lx, ly + 4, 2.6, 3.4, "#FFE885")

    # Glowing jack-o'-lantern Scarecrow on left
    b.line([(110, 480), (110, 654)], "#4C2B16", 7)
    b.line([(68, 526), (152, 526)], "#4C2B16", 6)
    b.ell(110, 504, 18, 15, "#E06D1F", "#1A0A04", 1.2)
    b.poly([(86, 492), (134, 492), (118, 472), (102, 472)], "#3A2116")
    b.ell(110, 492, 26, 4.5, "#4C2B16")
    with b.group(anim=a_flicker(1.8, 0.2, 0.65)):
        b.poly([(100, 500), (104, 495), (107, 500)], "#FFE86A")
        b.poly([(113, 500), (116, 495), (120, 500)], "#FFE86A")
        b.poly([(101, 508), (106, 512), (110, 509), (114, 512), (119, 508)], "#FFE86A")

    b.poly(
        [(72, 530), (148, 530), (138, 569), (152, 615), (125, 603),
         (110, 628), (95, 603), (68, 616), (82, 569)],
        "#2A170F",
        "#4C2B16",
        1.0,
    )
    for sx in (-1, 1):
        for dy in (-3, 1, 5):
            b.line([(110 + sx * 40, 526), (110 + sx * (49 + dy), 526 + dy)], "#E6B85C", 2)
    b.line([(110, 620), (92, 659)], "#4C2B16", 5)
    b.line([(110, 620), (130, 659)], "#4C2B16", 5)

    # Split-rail timber fence, crows & corn stalks
    b.line([(0, 626), (140, 635), (276, 620), (420, 632), (600, 617)], "#5C351A", 6)
    b.line([(0, 661), (154, 668), (303, 653), (455, 665), (600, 650)], "#5C351A", 6)
    for x, y, top in ((35, 674, 586), (135, 680, 594), (244, 662, 580),
                      (354, 672, 590), (470, 668, 582), (566, 658, 576)):
        b.line([(x, y), (x + 5, top), (x + 12, y)], "#593519", 5)
    for x, y in ((78, 514), (215, 613), (408, 623), (520, 612)):
        sprites.crow(b, x, y, 1.0)
    for x in (24, 53, 452, 483, 552, 578):
        b.line([(x, 686), (x + 3, 626)], "#34501F", 3)
        b.line([(x + 3, 651), (x - 8, 641)], "#48652A", 2)
        b.line([(x + 3, 663), (x + 13, 650)], "#48652A", 2)

    # Drifting autumn leaves
    rnd = random.Random(73)
    for i in range(12):
        lx = 40 + rnd.random() * 520
        ly = 360 + rnd.random() * 250
        col = "#E87A24" if i % 2 == 0 else "#FFC15E"
        with b.group(anim=a_float(10, 4.0 + rnd.random() * 2, rnd.random() * 4, dx=8)):
            b.ell(lx, ly, 4.5, 2.2, col, op=0.85)


def witch_scenery(b):
    tree = "#06110C"
    # Twisted ancient witch-wood trees with overarching canopy & hanging potion vials
    for base_x, d in ((68, 1), (532, -1)):
        b.poly(
            [
                (base_x - 18, 680), (base_x - 10, 520), (base_x - 46 * d, 442), (base_x - 36 * d, 436),
                (base_x - 4, 495), (base_x + 44 * d, 412), (base_x + 94 * d, 434), (base_x + 90 * d, 442),
                (base_x + 44 * d, 432), (base_x + 64 * d, 474), (base_x + 54 * d, 480), (base_x + 12, 522),
                (base_x + 20, 680),
            ],
            tree,
        )
        vx = base_x + (28 if d > 0 else 74) * d
        vy = 426 if d > 0 else 438
        with b.group(anim=a_sway(3.5, vx, vy, 4.4, 0.2 if d > 0 else 1.1)):
            b.line([(vx, vy), (vx, vy + 22)], "#4A7C59", 1.2)
            b.ell(vx, vy + 30, 7, 8, "#0F3022", "#5CFF8D", 1.0)
            b.ell(vx, vy + 32, 13, 13, "#5CFF8D", op=0.24)
            b.ell(vx, vy + 32, 4.5, 4.5, "#B8FFD0")

    # Glowing arcane rune ring on forest floor
    with b.group(anim=a_flicker(2.6, 0.2, 0.55)):
        b.ell(300, 668, 122, 23, None, "#5CFF8D", 1.6, op=0.55)
        b.ell(300, 668, 94, 17, None, "#7DFFAA", 1.2, op=0.42)

    # Wooden tripod & roaring green cauldron fire
    b.line([(212, 675), (275, 528)], "#2E1E15", 5)
    b.line([(388, 675), (325, 528)], "#2E1E15", 5)
    b.line([(300, 675), (300, 522)], "#231710", 4)
    b.oval(248, 652, 352, 680, "#5CFF8D", 0.42)
    with b.group(anim=a_flicker(1.2, 0.3, 0.6)):
        for fx in (-22, -8, 6, 20):
            b.poly([(300 + fx, 644), (293 + fx, 666), (307 + fx, 666)], "#5CFF8D")
            b.poly([(300 + fx, 652), (296 + fx, 666), (304 + fx, 666)], "#C8FFDC")

    # Heavy iron cauldron with moonlight rim & emerald brew
    b.oval(222, 548, 378, 666, "#0B1D15", 1.0, "#42B874", 1.6)
    b.ell(258, 594, 24, 34, "#1C4D36", op=0.38)
    b.rect(236, 536, 128, 18, "#0F291E", "#42B874", 1.2)
    b.oval(242, 531, 358, 549, "#5CFF8D", 0.95)
    b.ell(300, 540, 42, 4, "#C8FFDC", op=0.55)

    # Rising potion bubbles
    bubbles = (
        (272, 514, 6), (305, 496, 9), (328, 516, 5),
        (288, 474, 7), (316, 458, 5), (298, 436, 4), (278, 448, 3.5), (322, 430, 3),
    )
    for i, (bx, by, br) in enumerate(bubbles):
        with b.group(anim=a_float(8, 2.6 + i * 0.35, i * 0.45, dx=3)):
            b.oval(bx - br, by - br, bx + br, by + br, "#5CFF8D", 0.6)
            b.oval(bx - br * 0.4, by - br * 0.4, bx + br * 0.2, by + br * 0.2, "#E8FFF0", 0.75)

    # Bioluminescent forest mushrooms
    for mx, my, ms in ((146, 658, 1.0), (168, 664, 0.7), (434, 662, 0.85), (456, 656, 1.05)):
        b.rect(mx - 2.5 * ms, my - 10 * ms, 5 * ms, 14 * ms, "#D4F5DF")
        b.ell(mx, my - 11 * ms, 11 * ms, 6 * ms, "#296347", "#5CFF8D", 0.8)
        b.ell(mx - 3 * ms, my - 12 * ms, 1.8 * ms, 1.5 * ms, "#B8FFD0")
        b.ell(mx + 4 * ms, my - 11 * ms, 1.5 * ms, 1.2 * ms, "#B8FFD0")

    b.mist(((0, 676, 600, 44), (50, 662, 500, 42), (0, 725, 600, 48)), "#70E6A4", 0.22)
    b.fence("#050F0B")


def frankenstein_scenery(b):
    sil = "#050A14"
    bolts = (
        [(66, b.vy0 + 30), (96, 150), (84, 158), (114, 250), (100, 258), (114, 384)],
        [(548, b.vy0 + 40), (518, 160), (530, 168), (496, 262), (508, 270), (486, 384)],
    )
    for i, pts in enumerate(bolts):
        with b.group(anim=a_flash(6.5 + i * 1.7, 0.4 + i * 2.1)):
            b.line(pts, "#38BDF8", 9, 0.28)
            b.line(pts, "#9FE9FF", 4, 0.9)
            b.line(pts, "#FFFFFF", 1.8)
    with b.group(anim=a_flash(6.5, 0.4), anim_only=True):
        b.rect(b.vx0, b.vy0, b.vw, b.vh, "#BFEFFF", op=0.10)

    b.ground_polygon([(0, 632), (90, 612), (210, 598), (300, 592), (410, 600), (520, 616), (600, 634)],
                     "#07121F")
    b.rect(130, 520, 340, 148, sil)
    for x in range(130, 470, 24):
        b.rect(x + 2, 508, 14, 14, sil)
    for cx in (114, 486):
        b.rect(cx - 28, 470, 56, 198, sil)
        for x in (cx - 28, cx - 10, cx + 8):
            b.rect(x, 460, 12, 12, sil)
        b.poly([(cx - 36, 472), (cx, 414), (cx + 36, 472)], sil)
        b.line([(cx, 416), (cx, 390)], "#6C7A8C", 2.2)
        b.ell(cx, 386, 5, 5, "#CFF5FF", "#38BDF8", 1)
        with b.group(anim=a_flicker(0.9, cx / 100.0, 0.3)):
            b.ell(cx, 386, 13, 13, "#7FE3FF", op=0.35)
    b.rect(262, 446, 76, 74, sil)
    b.poly([(254, 448), (300, 404), (346, 448)], sil)
    b.ell(300, 462, 25, 22, "#0F4C75", "#7FE3FF", 1.5, 0.92)
    with b.group(anim=a_flicker(1.4, 0.2, 0.45)):
        b.ell(300, 462, 17, 14, "#38BDF8", op=0.7)
        b.ell(300, 462, 40, 36, "#38BDF8", op=0.14)
    b.line([(288, 462), (296, 452), (302, 468), (312, 458)], "#E8FBFF", 1.6)
    b.poly([(278, 668), (278, 612), (289, 596), (311, 596), (322, 612), (322, 668)], "#0A1A2A")
    with b.group(anim=a_flicker(2.0, 0.5, 0.55)):
        b.poly([(284, 668), (284, 614), (292, 603), (308, 603), (316, 614), (316, 668)], "#3DD6FF", op=0.5)

    windows = (
        (152, 548, "#7FE3FF"), (192, 548, "#FFE08A"), (352, 548, "#FFE08A"),
        (392, 548, "#7FE3FF"), (430, 548, "#FFE08A"), (170, 604, "#7FE3FF"),
        (230, 604, "#FFE08A"), (370, 604, "#7FE3FF"), (428, 604, "#FFE08A"),
        (102, 500, "#FFE08A"), (474, 500, "#7FE3FF"), (102, 560, "#7FE3FF"), (474, 560, "#FFE08A"),
    )
    for i, (x, y, c) in enumerate(windows):
        with b.group(anim=a_flicker(2.1 + (i % 4) * 0.4, i * 0.45, 0.55)):
            b.poly([(x, y + 22), (x, y + 8), (x + 6, y), (x + 12, y + 8), (x + 12, y + 22)], c)
    b.mist(((0, 664, 600, 46), (60, 650, 480, 44), (0, 720, 600, 56)), "#6FD3FF", 0.16)
    b.fence("#040A14", 702)
    for i, (x, y) in enumerate(((60, 330), (540, 350), (330, 330))):
        with b.group(anim=a_twinkle(1.2 + i * 0.3, i * 0.4, 0.1)):
            b.line([(x - 6, y), (x + 6, y)], "#CFF5FF", 1.2)
            b.line([(x, y - 6), (x, y + 6)], "#CFF5FF", 1.2)


def _marigold(b, x, y, r, tone=0):
    petal, edge, core = (("#FFB000", "#E07B00", "#B34700"), ("#FF9500", "#C86A00", "#8A3A00"))[int(tone) % 2]
    for k in range(8):
        a = math.radians(k * 45)
        b.ell(x + r * 0.6 * math.cos(a), y + r * 0.6 * math.sin(a), r * 0.46, r * 0.46, petal, edge, 0.4)
    b.ell(x, y, r * 0.42, r * 0.42, core)


def bone_scenery(b):
    ground = "#1C0B2A"
    colors = ("#FF6FB5", "#FFB000", "#4FC3F7", "#7BE04A", "#FFF8E7", "#B388FF")
    for row, (y0, sag) in enumerate(((98, 22), (126, 16))):
        x = b.vx0 - 10
        string = []
        while x <= b.vx1 + 10:
            t = (x - b.vx0) / b.vw
            string.append((x, y0 + sag * math.sin(math.pi * t)))
            x += 8
        b.line(string, "#2A1A38", 1.4, 0.9)
        x = b.vx0 + 6
        n = 0
        while x < b.vx1 - 14:
            t = (x - b.vx0) / b.vw
            ty = y0 + sag * math.sin(math.pi * t)
            col = colors[(n + row * 2) % len(colors)]
            with b.group(anim=a_sway(5, x + 11, ty, 3.0 + (n % 5) * 0.3, n * 0.35)):
                b.poly([(x, ty), (x + 22, ty), (x + 22, ty + 26), (x + 11, ty + 20), (x, ty + 26)], col, op=0.95)
                b.ell(x + 11, ty + 8, 3.2, 3.2, "#2A123B")
                b.poly([(x + 3, ty + 20), (x + 6, ty + 14), (x + 8, ty + 20)], "#2A123B")
                b.poly([(x + 14, ty + 20), (x + 16, ty + 14), (x + 19, ty + 20)], "#2A123B")
            x += 27
            n += 1
    b.ground_polygon([(0, 664), (150, 656), (300, 662), (450, 656), (600, 664)], ground)
    arch = [(300 + 142 * math.cos(math.radians(a)), 566 - 136 * math.sin(math.radians(a)))
            for a in range(180, -1, -6)]
    b.poly(arch + [(442, 668), (158, 668)], "#190A28", op=0.9)
    b.line(arch, "#3E7A2E", 8)
    for i, (x, y) in enumerate(arch[::2]):
        _marigold(b, x, y, 9.5, i)

    tiers = ((150, 594, 300, 74, "#2A123B"), (200, 542, 200, 52, "#33174A"), (240, 496, 120, 46, "#3C1B56"))
    for x, y, w, h, c in tiers:
        b.rect(x, y, w, h, c)
        b.rect(x, y, w, 5, "#FFB000")
        for k in range(int(w // 20)):
            b.poly([(x + 10 + k * 20, y + 6), (x + 20 + k * 20, y + 6), (x + 15 + k * 20, y + 15)], "#FF6FB5")
    for x in range(164, 440, 26):
        _marigold(b, x, 592, 8, x // 26)
    for x in range(214, 392, 26):
        _marigold(b, x, 540, 7, x // 26)

    sprites.candle(b, 214, 508, 0.5, b.theme)
    sprites.candle(b, 386, 508, 0.5, b.theme)
    sprites.candle(b, 178, 560, 0.5, b.theme)
    sprites.candle(b, 422, 560, 0.5, b.theme)
    sprites.skull(b, 300, 470, 1.15, b.theme)
    sprites.skull(b, 514, 566, 1.45, b.theme)
    sprites.skull(b, 84, 600, 1.15, b.theme)

    rnd = random.Random(31)
    for _ in range(46):
        x = rnd.uniform(b.vx0, b.vx1)
        y = rnd.uniform(650, 700)
        b.ell(x, y, 4.2, 2.2, rnd.choice(("#FFB000", "#FF9500", "#FFD35A")), op=0.9)
    for _ in range(14):
        x = rnd.uniform(b.vx0, b.vx1)
        y = rnd.uniform(180, 600)
        col = rnd.choice(("#FFB000", "#FF9500"))
        with b.group(anim=a_float(14, 5 + rnd.random() * 3, rnd.random() * 5, dx=8)):
            b.ell(x, y, 4, 2.2, col, op=0.85)
    b.mist(((0, 690, 600, 40),), "#FF9A3C", 0.10)


def carnival_scenery(b):
    red, cream = "#C1121F", "#FFF1DC"
    b.ground_polygon([(0, 588), (150, 582), (300, 590), (450, 584), (600, 588)], "#1A0A24")
    apex = (190, 404)
    for i in range(8):
        x0 = 50 + i * 35
        b.poly([apex, (x0, 498), (x0 + 35, 498)], red if i % 2 == 0 else cream)
    for i in range(8):
        b.rect(54 + i * 34, 498, 34, 62, "#B01826" if i % 2 == 0 else "#F3DDBF")
    for i in range(8):
        b.ell(50 + i * 35 + 17.5, 498, 17.5, 10, red if i % 2 else cream)
    b.line([apex, (190, 372)], "#3A2347", 2.5)
    b.poly([(190, 372), (216, 380), (190, 388)], "#FFD23F")
    b.poly([(172, 560), (172, 530), (190, 514), (208, 530), (208, 560)], "#2A0F1E")
    with b.group(anim=a_flicker(2.2, 0.3, 0.55)):
        b.poly([(177, 560), (177, 532), (190, 520), (203, 532), (203, 560)], "#FFB347", op=0.65)
    for i in range(9):
        x = 50 + i * 35
        with b.group(anim=a_twinkle(1.1 + (i % 3) * 0.25, i * 0.3, 0.2)):
            b.ell(x, 498, 3, 3, "#FFE680")

    hub, radius = (440, 508), 92
    for dx in (-36, 36):
        b.line([hub, (hub[0] + dx, 600)], "#2A1233", 5)
    b.line([(hub[0] - 52, 600), (hub[0] + 52, 600)], "#2A1233", 5)
    with b.group(anim=a_spin(hub[0], hub[1], 52)):
        b.ell(hub[0], hub[1], radius, radius, None, "#FF5D8F", 3.2)
        b.ell(hub[0], hub[1], radius * 0.62, radius * 0.62, None, "#FFD23F", 1.6)
        for k in range(12):
            a = math.radians(k * 30)
            bx, by = hub[0] + radius * math.cos(a), hub[1] + radius * math.sin(a)
            b.line([hub, (bx, by)], "#FFD23F", 1.4)
            b.ell(bx, by, 2.8, 2.8, "#FFE680" if k % 2 else "#FF9AC1")
        for k in range(8):
            a = math.radians(k * 45 + 15)
            gx, gy = hub[0] + radius * math.cos(a), hub[1] + radius * math.sin(a)
            with b.group(anim=a_spin(gx, gy, 52, -360)):
                b.line([(gx, gy), (gx, gy + 7)], "#CFC3DD", 1.2)
                b.rect(gx - 8, gy + 7, 16, 12,
                       ("#FF5D8F", "#4FC3F7", "#FFD23F", "#7BE04A")[k % 4], "#1A0A24", 0.8, r=3)
    b.ell(hub[0], hub[1], 7, 7, "#FFD23F", "#1A0A24", 1)
    b.mist(((0, 640, 600, 44), (40, 664, 520, 46), (0, 718, 600, 52)), "#FF8FC4", 0.14)

    for i in range(4):
        b.rect(520 + i * 12, 600, 12, 56, red if i % 2 == 0 else cream)
    b.poly([(514, 602), (574, 602), (566, 584), (522, 584)], "#FFD23F")
    b.rect(526, 618, 36, 18, "#2A0F1E")
    with b.group(anim=a_flicker(1.8, 0.6, 0.55)):
        b.rect(528, 620, 32, 14, "#FFB347", op=0.8)

    for i, (x, y, c) in enumerate(((78, 372, "#FF5D8F"), (118, 350, "#FFD23F"), (96, 340, "#4FC3F7"))):
        with b.group(anim=a_float(8, 4.2 + i * 0.5, i * 0.8, dx=3)):
            b.line([(x, y + 15), (x + 3, y + 60)], "#CFC3DD", 0.9)
            b.ell(x, y, 9.5, 12, c)
            b.ell(x - 3, y - 4, 2.2, 3.2, "#FFFFFF", op=0.55)


def masquerade_scenery(b):
    """Phantom Masquerade: Gothic ballroom windows, crystal chandelier & velvet drapes."""
    b.ground_polygon(
        [(0, 592), (75, 574), (140, 592), (225, 568), (300, 582), (375, 568), (460, 592), (525, 574), (600, 592)],
        "#180720",
    )

    arch_centers = (142, 300, 458)
    for idx, cx in enumerate(arch_centers):
        w = 84 if idx == 1 else 68
        top_y = 426 if idx == 1 else 444
        base_y = 588
        hw = w / 2.0

        arch_pts = [(cx - hw, base_y), (cx - hw, top_y + 34)]
        for a in range(180, -1, -18):
            rad = math.radians(a)
            arch_pts.append((cx + hw * math.cos(rad), top_y + 34 - 38 * math.sin(rad)))
        arch_pts.append((cx + hw, base_y))
        b.poly(arch_pts, "#230B2E", "#8B5A2B", 2.0)

        inner_hw = hw - 6
        glass_pts = [(cx - inner_hw, base_y - 4), (cx - inner_hw, top_y + 36)]
        for a in range(180, -1, -18):
            rad = math.radians(a)
            glass_pts.append((cx + inner_hw * math.cos(rad), top_y + 36 - 32 * math.sin(rad)))
        glass_pts.append((cx + inner_hw, base_y - 4))
        with b.group(anim=a_flicker(3.2 + idx * 0.5, idx * 0.6, 0.78)):
            b.poly(glass_pts, "#6B1D4A" if idx == 1 else "#4E143B", op=0.92)
            b.ell(cx, top_y + 30, inner_hw * 0.65, 20, "#F4C95D", op=0.28)
            b.ell(cx, top_y + 72, inner_hw * 0.75, 42, "#E07A5F", op=0.22)

        b.line([(cx, top_y + 4), (cx, base_y - 4)], "#16071E", 2.0)
        b.line([(cx - inner_hw, top_y + 56), (cx + inner_hw, top_y + 56)], "#16071E", 1.8)
        b.line([(cx - inner_hw, top_y + 100), (cx + inner_hw, top_y + 100)], "#16071E", 1.8)
        b.ell(cx, top_y + 26, 9, 9, None, "#F4C95D", 1.1, op=0.6)

    # Grand ballroom balustrade & marble floor
    b.ground_polygon([(0, 588), (300, 584), (600, 588)], "#120519")
    b.rect(b.vx0 - 20, 586, b.vw + 40, 6, "#34143F", "#F4C95D", 0.7)
    for x in range(28, 573, 28):
        b.rect(x - 3, 592, 6, 36, "#240B2E")
    b.rect(b.vx0 - 20, 626, b.vw + 40, 6, "#2C1038")

    for fx in (120, 210, 300, 390, 480):
        b.line([(fx, 632), (300 + (fx - 300) * 1.65, 780)], "#F4C95D", 0.7, op=0.16)

    # Crystal chandelier centered below the banner
    b.line([(300, 400), (300, 424)], "#F4C95D", 2.0)
    with b.group(anim=a_sway(1.2, 300, 400, 5.5, 0.2)):
        b.line([(248, 444), (274, 456), (300, 446), (326, 456), (352, 444)], "#F4C95D", 2.0)
        b.line([(264, 434), (300, 442), (336, 434)], "#D9A441", 1.4)
        for dx, dy in ((-46, 452), (-24, 462), (0, 466), (24, 462), (46, 452)):
            b.poly(
                [(300 + dx, dy), (300 + dx + 3, dy + 6), (300 + dx, dy + 12), (300 + dx - 3, dy + 6)],
                "#FFF8E7", "#F4C95D", 0.6, op=0.85,
            )
        for cx, cy in ((248, 434), (274, 444), (300, 430), (326, 444), (352, 434)):
            b.rect(cx - 2, cy, 4, 11, "#FFF5E0")
            with b.group(anim=a_flicker(1.4 + (cx % 5) * 0.2, cx / 100.0, 0.65)):
                b.ell(cx, cy - 4, 7, 9, "#FFB347", op=0.24)
                b.poly([(cx, cy - 10), (cx - 2.5, cy - 3), (cx, cy), (cx + 2.5, cy - 3)], "#FFE08A")

    # Flanking wrought-iron candelabras
    for cx in (196, 404):
        b.line([(cx, 540), (cx, 628)], "#1E0B28", 4)
        b.poly([(cx - 12, 628), (cx, 616), (cx + 12, 628)], "#1E0B28", "#F4C95D", 0.8)
        b.line([(cx - 14, 548), (cx, 560), (cx + 14, 548)], "#F4C95D", 1.8)
        for dx in (-14, 0, 14):
            b.rect(cx + dx - 2, 536, 4, 12, "#FFF3DC")
            with b.group(anim=a_flicker(1.3 + abs(dx) * 0.03, (cx + dx) / 90.0, 0.6)):
                b.ell(cx + dx, 532, 8, 10, "#FFBE55", op=0.22)
                b.poly([(cx + dx, 526), (cx + dx - 2.5, 533), (cx + dx + 2.5, 533)], "#FFE599")

    # Crimson velvet theater curtains
    b.poly(
        [(b.vx0 - 20, b.vy0), (54, b.vy0), (44, 290), (24, 430), (44, 624), (b.vx0 - 20, 636)],
        "#3B0A23", "#F4C95D", 1.1, op=0.94,
    )
    b.poly(
        [(b.vx1 + 20, b.vy0), (546, b.vy0), (556, 290), (576, 430), (556, 624), (b.vx1 + 20, 636)],
        "#3B0A23", "#F4C95D", 1.1, op=0.94,
    )
    b.line([(b.vx0 - 10, 422), (24, 430), (42, 422)], "#F4C95D", 2.5)
    b.line([(b.vx1 + 10, 422), (576, 430), (558, 422)], "#F4C95D", 2.5)

    # Floating golden embers
    rnd = random.Random(88)
    for _ in range(16):
        ex = 65 + rnd.random() * 470
        ey = 395 + rnd.random() * 240
        r = 1.4 + rnd.random() * 1.4
        with b.group(anim=a_float(8, 3.6 + rnd.random() * 2.4, rnd.random() * 4, dx=4)):
            b.ell(ex, ey, r * 2.2, r * 2.2, "#F4C95D", op=0.25)
            b.ell(ex, ey, r, r, "#FFF4CE", op=0.9)

    b.mist(((0, 656, 600, 46), (40, 672, 520, 48), (0, 722, 600, 52)), "#C0548A", 0.14)


THEMES = {
    "Midnight Moon": {
        "tagline": "Haunted manor under an amber harvest moon",
        "top": "#14071F", "bottom": "#2D1600", "accent": "#FF8C38", "moon": "#FFF1C7",
        "glow": "#FFB85C", "invite_text": "#FFB347", "title_text": "#FFF9EE",
        "title_flicker": "#FFD89E", "subtitle_text": "#F2E6FF", "footer_text": "#FFFDF8",
        "footer_muted": "#E8DCF5", "shadow": "#0B0414", "plaque_bg": "#0A0412",
        "ghost_tint": "#EDE6FF", "ridges": (("#170B20", _RIDGE_BACK), ("#100817", _RIDGE_FRONT)),
        "stars": "#E8D8FF", "moon_style": "plain", "cobwebs": True, "bat_style": "bat",
        "mascot": (112, 478, 1.55, None), "scenery": midnight_scenery,
    },
    "Blood Moon": {
        "tagline": "Crimson eclipse over an iron-gated churchyard",
        "top": "#25030B", "bottom": "#720D1B", "accent": "#FF6B73", "moon": "#A8323B",
        "glow": "#C62035", "invite_text": "#FFA3A8", "title_text": "#FFF5F5",
        "title_flicker": "#FFB8BC", "subtitle_text": "#FFE0E2", "footer_text": "#FFF9F9",
        "footer_muted": "#F5D0D3", "shadow": "#140105", "plaque_bg": "#160207",
        "ghost_tint": "#FFE4E6", "ridges": (("#310912", _RIDGE_BACK), ("#1C0710", _RIDGE_FRONT)),
        "stars": None, "moon_style": "blood", "cobwebs": False, "bat_style": "spider",
        "mascot": (118, 470, 1.55, "horns"), "scenery": blood_scenery,
    },
    "Harvest Night": {
        "tagline": "Rustic barn, spinning windmill & scarecrow field at dusk",
        "top": "#28150D", "bottom": "#A34E1C", "accent": "#FFC15E", "moon": "#FFE2A0",
        "glow": "#E8993D", "invite_text": "#FFD97D", "title_text": "#FFFDF7",
        "title_flicker": "#FFE799", "subtitle_text": "#FFF2D6", "footer_text": "#FFFDF8",
        "footer_muted": "#F7E5C8", "shadow": "#1A0A04", "plaque_bg": "#180903",
        "ghost_tint": "#FFF3DC", "ridges": (("#422112", _RIDGE_BACK), ("#28140E", _RIDGE_FRONT)),
        "stars": None, "moon_style": "plain", "cobwebs": False, "bat_style": "crow",
        "mascot": (524, 552, 1.42, "straw_hat"), "scenery": harvest_scenery,
    },
    "Witch's Brew": {
        "tagline": "Emerald forest clearing & bubbling cauldron",
        "top": "#061811", "bottom": "#153D2B", "accent": "#5CFF8D", "moon": "#D9FFE6",
        "glow": "#42D67E", "invite_text": "#7DFFAA", "title_text": "#F5FFF8",
        "title_flicker": "#9EFFBE", "subtitle_text": "#DCFFE8", "footer_text": "#F7FFF9",
        "footer_muted": "#D4F5DF", "shadow": "#03120B", "plaque_bg": "#03130C",
        "ghost_tint": "#DFFFEC", "ridges": (("#0D2A1E", _RIDGE_BACK), ("#081C14", _RIDGE_FRONT)),
        "stars": "#B8FFD0", "moon_style": "plain", "cobwebs": False, "bat_style": "wisp",
        "pumpkin_color": "#7DFFAA", "brew": "#5CFF8D",
        "mascot": (158, 540, 1.45, "witch_hat"), "scenery": witch_scenery,
    },
    "Frankenstein Lab": {
        "tagline": "Stormy spire & crackling high-voltage dome",
        "top": "#030B1A", "bottom": "#0B3350", "accent": "#3DD6FF", "moon": "#DDF6FF",
        "glow": "#38BDF8", "invite_text": "#7FE3FF", "title_text": "#F2FBFF",
        "title_flicker": "#9FE9FF", "subtitle_text": "#D5F1FF", "footer_text": "#F7FDFF",
        "footer_muted": "#C8E6F5", "shadow": "#020813", "plaque_bg": "#030A16",
        "ghost_tint": "#D9F2FF", "ridges": (("#07162A", [(0, 590), (120, 548), (250, 580), (380, 540), (520, 575), (600, 560)]),),
        "stars": "#BDEBFF", "moon_style": "plain", "cobwebs": False, "bat_style": "bat",
        "pumpkin_color": "#8BE04E", "pumpkin_glow": "#8BE04E", "bat_eye": "#7FE3FF",
        "mascot": (300, 598, 1.35, "bolts"), "scenery": frankenstein_scenery,
    },
    "Bone / Día de Muertos": {
        "tagline": "Marigold ofrenda, papel picado & sugar skulls",
        "top": "#14082B", "bottom": "#5B1F4A", "accent": "#FFB000", "moon": "#FFF6DC",
        "glow": "#FFB000", "invite_text": "#FFC94D", "title_text": "#FFF9EA",
        "title_flicker": "#FFD97A", "subtitle_text": "#FFEFD0", "footer_text": "#FFFBF2",
        "footer_muted": "#F6E3BE", "shadow": "#12061F", "plaque_bg": "#12061F",
        "ghost_tint": "#FFF6E0", "ridges": (("#2A1040", [(0, 600), (100, 566), (220, 590), (340, 556), (470, 584), (600, 568)]),),
        "stars": "#FFE7A3", "moon_style": "marigold", "cobwebs": False, "bat_style": "bat",
        "pumpkin_color": "#FF9F1C", "skull_style": "sugar", "bat_color": "#1A0A2A", "bat_eye": "#FFB000",
        "mascot": (96, 468, 1.5, "marigold"), "scenery": bone_scenery,
    },
    "Haunted Carnival": {
        "tagline": "Midnight big-top & slowly turning Ferris wheel",
        "top": "#150524", "bottom": "#52123F", "accent": "#FFD23F", "moon": "#FFF3C2",
        "glow": "#FF5D8F", "invite_text": "#FFD23F", "title_text": "#FFF8E8",
        "title_flicker": "#FFD9A0", "subtitle_text": "#FFE9F4", "footer_text": "#FFFBF5",
        "footer_muted": "#F6D7E6", "shadow": "#0F0418", "plaque_bg": "#12041B",
        "ghost_tint": "#F4E9FF", "ridges": (("#2B0C34", [(0, 540), (140, 500), (300, 530), (450, 496), (600, 530)]),),
        "stars": "#FFE3F1", "moon_style": "plain", "cobwebs": False, "bat_style": "bat",
        "pumpkin_color": "#FF6B35", "bat_eye": "#FFD23F",
        "mascot": (96, 590, 1.4, "party_hat"), "scenery": carnival_scenery,
    },
    "Phantom Masquerade": {
        "tagline": "Gilded cathedral ballroom, crystal chandelier & velvet drapes",
        "top": "#0E051A", "bottom": "#481035", "accent": "#F4C95D", "moon": "#FFF3CE",
        "glow": "#E6A946", "invite_text": "#F7D97E", "title_text": "#FFF9ED",
        "title_flicker": "#FFE09B", "subtitle_text": "#F7DFEE", "footer_text": "#FFFDF7",
        "footer_muted": "#EDD6E4", "shadow": "#0B0314", "plaque_bg": "#100518",
        "ghost_tint": "#F9EFFB", "ridges": (("#240B29", [(0, 560), (140, 524), (300, 548), (460, 520), (600, 558)]),),
        "stars": "#FBE6A6", "moon_style": "filigree", "cobwebs": False, "bat_style": "bat",
        "pumpkin_color": "#E8873A", "pumpkin_glow": "#F4C95D", "bat_color": "#1B0921", "bat_eye": "#F4C95D",
        "mascot": (116, 558, 1.45, "masquerade_mask"), "scenery": masquerade_scenery,
    },
}
DEFAULT_THEME = "Midnight Moon"
