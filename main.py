#!/usr/bin/env python3
"""Original picture: a corgi astronaut slurping ramen in zero gravity.

Drawn entirely with Pillow shapes in this file -- no stock art, no GIF.
Deterministic: fixed coordinates, no randomness, no clock.
Writes /output/entry.png (1024x1024); OUTPUT env overrides for local runs.
"""
import math
import os

from PIL import Image, ImageDraw

S = 2                      # supersample factor, downscaled at the end
W = H = 1024
INK = (24, 28, 52)         # outline navy
CREAM = (255, 243, 222)
ORANGE = (232, 138, 58)
ORANGE_D = (196, 102, 34)
PINK = (244, 150, 150)
SUIT = (244, 247, 252)
SUIT_SH = (196, 208, 226)
RED = (222, 74, 74)
TEAL = (46, 174, 178)
NOODLE = (250, 206, 110)
BROTH = (238, 154, 62)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def ell(d, xy, fill, outline=None, width=0):
    d.ellipse(box(*xy), fill=fill, outline=outline,
              width=sc(width) if width else 1)


def circ(d, cx, cy, r, fill, outline=None, width=0):
    ell(d, (cx - r, cy - r, cx + r, cy + r), fill, outline, width)


def line(d, pts, fill, width, joint="curve"):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill,
           width=sc(width), joint=joint)
    for x, y in (pts[0], pts[-1]):          # round caps
        circ(d, x, y, width / 2, fill)


def poly(d, pts, fill, outline=None, width=0):
    p = [(sc(x), sc(y)) for x, y in pts]
    d.polygon(p, fill=fill)
    if outline:
        d.line(p + [p[0]], fill=outline, width=sc(width), joint="curve")


def curve_pts(p0, p1, p2, p3, n=48):
    """Cubic Bezier sample points."""
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def rotated_ellipse(img, cx, cy, rx, ry, angle, fill, outline=None, width=0):
    """Ellipse on its own layer, rotated, pasted centred at (cx, cy)."""
    pad = sc(width + 4)
    layer = Image.new("RGBA", (sc(2 * rx) + 2 * pad, sc(2 * ry) + 2 * pad),
                      (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([pad, pad, pad + sc(2 * rx), pad + sc(2 * ry)],
              fill=fill + (255,),
              outline=(outline + (255,)) if outline else None,
              width=sc(width) if width else 1)
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(layer, (sc(cx) - layer.width // 2,
                                sc(cy) - layer.height // 2))


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.38
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    poly(d, pts, fill)


def draw_background(img, d):
    # cabin wall: deep navy with a soft radial glow behind the window
    for i in range(60, 0, -1):
        t = i / 60
        col = (int(16 + 26 * (1 - t)), int(22 + 30 * (1 - t)),
               int(52 + 52 * (1 - t)))
        circ(d, 640, 430, 120 + 11 * i, col)
    d.rectangle(box(0, 0, W, H), outline=None)
    # wall panels + rivets
    for x in (70, 955):
        line(d, [(x, 40), (x, 984)], (52, 66, 112), 5)
    for x, y in [(70, 90), (70, 500), (70, 910), (955, 90), (955, 500),
                 (955, 910), (150, 955), (880, 955)]:
        circ(d, x, y, 9, (90, 108, 156), INK, 3)
        circ(d, x - 3, y - 3, 3, (170, 188, 224))
    # little wall sign, top-left
    d.rounded_rectangle(box(96, 78, 300, 150), radius=sc(16),
                        fill=(30, 42, 82), outline=(96, 118, 172), width=sc(4))
    circ(d, 140, 114, 20, TEAL, INK, 4)
    poly(d, [(140, 100), (150, 122), (130, 122)], CREAM)
    for i, wlen in enumerate((96, 70, 84)):
        line(d, [(178, 98 + 17 * i), (178 + wlen, 98 + 17 * i)],
             (150, 172, 218), 8)


def draw_window(img, d):
    cx, cy, r = 648, 428, 330
    # space inside the porthole, clipped to the circle
    space = Image.new("RGBA", (sc(W), sc(H)), (0, 0, 0, 0))
    sd = ImageDraw.Draw(space)
    circ(sd, cx, cy, r, (10, 16, 44))
    # stars
    stars = [(420, 210, 7), (520, 150, 5), (760, 180, 8), (880, 300, 6),
             (460, 330, 5), (840, 470, 5), (700, 250, 5), (580, 300, 4),
             (905, 420, 7), (390, 470, 5), (640, 140, 6), (800, 560, 4)]
    for x, y, rr in stars:
        star(sd, x, y, rr * 2.2, (255, 240, 190))
        circ(sd, x, y, rr * 0.55, (255, 255, 240))
    for x, y in [(480, 260), (730, 330), (860, 210), (540, 420), (660, 520)]:
        circ(sd, x, y, 3, (200, 220, 255))
    # Earth: strongly curved blue limb rising into the window, so the
    # planet reads as a planet at thumbnail size, not a flat band.
    ell(sd, (cx - 370, cy + 78, cx + 370, cy + 818), (46, 122, 220))
    ell(sd, (cx - 330, cy + 96, cx + 300, cy + 700), (66, 148, 236))
    # continents: smaller green islands following the curve
    for ex, ey, rx, ry, ang in [(486, 618, 74, 30, -22), (660, 566, 96, 34, 6),
                                (838, 634, 66, 28, 26), (574, 694, 82, 30, -8),
                                (760, 724, 74, 28, 14)]:
        rotated_ellipse(space, ex, ey, rx, ry, ang, (84, 196, 120))
        rotated_ellipse(space, ex - 18, ey - 8, rx // 2, ry // 2, ang,
                        (116, 214, 140))
    # cloud swirls, kept off the limb line so the curve stays clean
    for ex, ey, rx, ry, ang in [(540, 656, 92, 20, -14), (742, 626, 104, 22, 8),
                                (636, 752, 118, 24, -4), (866, 700, 62, 17, 20),
                                (452, 716, 68, 18, 12)]:
        rotated_ellipse(space, ex, ey, rx, ry, ang, (240, 248, 255))
    # atmosphere rim light along the limb
    sd.arc(box(cx - 370, cy + 78, cx + 370, cy + 818), start=180, end=360,
           fill=(150, 216, 255), width=sc(12))
    sd.arc(box(cx - 352, cy + 96, cx + 352, cy + 800), start=186, end=354,
           fill=(215, 242, 255), width=sc(6))
    # clip to porthole
    mask = Image.new("L", (sc(W), sc(H)), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=255)
    img.paste(space, (0, 0), mask)
    # porthole frame: chunky ring + bolts + glass shine
    d.ellipse(box(cx - r - 26, cy - r - 26, cx + r + 26, cy + r + 26),
              outline=(120, 140, 186), width=sc(34))
    d.ellipse(box(cx - r - 43, cy - r - 43, cx + r + 43, cy + r + 43),
              outline=INK, width=sc(7))
    d.ellipse(box(cx - r - 9, cy - r - 9, cx + r + 9, cy + r + 9),
              outline=INK, width=sc(6))
    for i in range(12):
        ang = math.pi / 6 * i + 0.26
        bx, by = cx + (r + 26) * math.cos(ang), cy + (r + 26) * math.sin(ang)
        circ(d, bx, by, 11, (168, 186, 220), INK, 4)
        circ(d, bx - 3, by - 3, 3.5, (235, 244, 255))
    shine = curve_pts((430, 300), (500, 190), (640, 130), (770, 150))
    line(d, shine, (255, 255, 255), 16)
    # soften the shine by redrawing space-tinted core
    line(d, shine, (190, 220, 255), 7)


def draw_corgi(img, d):
    # --- backpack behind the body ---
    d.rounded_rectangle(box(150, 470, 300, 720), radius=sc(42),
                        fill=(214, 224, 240), outline=INK, width=sc(7))
    d.rounded_rectangle(box(176, 510, 274, 600), radius=sc(22),
                        fill=TEAL, outline=INK, width=sc(5))
    circ(d, 225, 652, 26, RED, INK, 5)
    circ(d, 225, 652, 10, CREAM)
    line(d, [(196, 700), (254, 700)], INK, 7)

    # --- stubby legs paddling in zero-G (behind suit hem) ---
    rotated_ellipse(img, 330, 838, 74, 40, 32, SUIT, INK, 7)
    rotated_ellipse(img, 560, 852, 74, 40, -28, SUIT, INK, 7)
    rotated_ellipse(img, 282, 872, 46, 30, 32, RED, INK, 6)   # boot
    rotated_ellipse(img, 612, 882, 46, 30, -28, RED, INK, 6)  # boot
    line(d, [(258, 856), (306, 888)], CREAM, 10)
    line(d, [(588, 866), (636, 898)], CREAM, 10)

    # --- tail nub poking out of the suit ---
    circ(d, 268, 742, 44, ORANGE, INK, 7)
    circ(d, 252, 726, 20, CREAM)

    # --- chubby suit body, tilted as if drifting ---
    rotated_ellipse(img, 445, 665, 205, 185, 8, SUIT, INK, 8)
    rotated_ellipse(img, 470, 720, 150, 118, 8, (255, 255, 255))
    # belly shading crescent
    d.arc(box(300, 540, 640, 830), start=35, end=150, fill=SUIT_SH, width=sc(20))
    # chest control panel
    d.rounded_rectangle(box(408, 600, 548, 706), radius=sc(24),
                        fill=(226, 234, 248), outline=INK, width=sc(6))
    circ(d, 448, 640, 17, RED, INK, 4)
    circ(d, 498, 640, 17, TEAL, INK, 4)
    circ(d, 448, 640, 6, (255, 200, 190))
    for i in range(3):
        line(d, [(430, 676 + 0), (430 + 34 * i, 676)], INK, 0) if False else None
    d.rounded_rectangle(box(428, 668, 528, 690), radius=sc(9),
                        fill=(70, 96, 150), outline=INK, width=sc(4))
    line(d, [(438, 679), (470, 679), (484, 672), (500, 686), (518, 679)],
         (140, 240, 200), 5)
    # mission patch: tiny ramen bowl, low on the belly where nothing covers it
    circ(d, 338, 700, 36, (255, 214, 120), INK, 5)
    d.pieslice(box(314, 684, 362, 732), start=0, end=180, fill=RED, outline=INK,
               width=sc(4))
    line(d, [(326, 688), (334, 672), (344, 688), (352, 672)], INK, 4)
    # suit stripes on the sides
    d.arc(box(258, 520, 560, 800), start=120, end=205, fill=RED, width=sc(16))
    d.arc(box(340, 520, 650, 820), start=-25, end=45, fill=TEAL, width=sc(16))

    # --- left arm reaching for the cup, right arm waving free ---
    line(d, curve_pts((590, 640), (680, 660), (720, 700), (742, 752)),
         SUIT, 74)
    line(d, curve_pts((590, 640), (680, 660), (720, 700), (742, 752)),
         INK, 0) if False else None
    circ(d, 748, 764, 42, SUIT, INK, 7)          # glove
    for dx, dy in [(-24, -30), (2, -40), (26, -26)]:
        circ(d, 748 + dx, 764 + dy, 15, SUIT, INK, 5)
    line(d, curve_pts((300, 620), (215, 585), (180, 520), (196, 452)),
         SUIT, 70)
    circ(d, 200, 438, 40, SUIT, INK, 7)          # waving glove
    for dx, dy in [(-28, -24), (-6, -38), (18, -30), (32, -8)]:
        circ(d, 200 + dx, 438 + dy, 14, SUIT, INK, 5)
    circ(d, 200, 446, 15, PINK)                  # paw pad
    for dx, dy in [(-24, -18), (0, -26), (24, -18)]:
        circ(d, 200 + dx, 446 + dy, 8, PINK)
    # arm outlines (thin ink strokes along the sleeves)
    line(d, curve_pts((596, 606), (684, 628), (726, 676), (750, 724)), INK, 6)
    line(d, curve_pts((272, 592), (196, 548), (164, 486), (172, 430)), INK, 6)

    # --- ears (behind helmet glass, poking up inside it) ---
    poly(d, [(330, 330), (300, 168), (418, 252)], ORANGE, INK, 7)
    poly(d, [(560, 330), (592, 168), (474, 252)], ORANGE, INK, 7)
    poly(d, [(338, 300), (322, 212), (392, 262)], PINK)
    poly(d, [(554, 300), (570, 212), (500, 262)], PINK)

    # --- head: big, round, cheerful ---
    ell(d, (292, 238, 600, 540), ORANGE, INK, 8)
    # white blaze + muzzle
    ell(d, (392, 300, 500, 520), CREAM)
    ell(d, (352, 400, 545, 545), CREAM)
    # cheek fluff shading
    d.arc(box(300, 330, 470, 540), start=95, end=175, fill=ORANGE_D, width=sc(14))
    d.arc(box(430, 330, 596, 540), start=5, end=85, fill=ORANGE_D, width=sc(14))
    # blush
    rotated_ellipse(img, 356, 452, 34, 20, -12, (250, 170, 150))
    rotated_ellipse(img, 540, 452, 34, 20, 12, (250, 170, 150))
    # eyes: happy, glancing down-right at the noodles
    for ex in (392, 500):
        ell(d, (ex - 26, 356, ex + 26, 420), (38, 30, 34))
        circ(d, ex + 9, 378, 9, (255, 255, 255))
        circ(d, ex - 7, 402, 5, (255, 255, 255))
    # brows raised in delight
    d.arc(box(356, 322, 428, 372), start=200, end=335, fill=INK, width=sc(9))
    d.arc(box(464, 322, 536, 372), start=205, end=340, fill=INK, width=sc(9))
    # nose + open slurping mouth
    ell(d, (420, 438, 474, 478), (44, 34, 40))
    circ(d, 436, 452, 7, (255, 255, 255))
    ell(d, (414, 478, 484, 540), (122, 44, 48), INK, 6)   # open mouth
    ell(d, (430, 506, 470, 540), (240, 130, 140))          # tongue
    # fang
    poly(d, [(424, 484), (440, 484), (431, 504)], (255, 255, 255), INK, 3)

    # --- helmet bubble over the head ---
    glass = Image.new("RGBA", (sc(W), sc(H)), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glass)
    gd.ellipse(box(238, 128, 654, 584), fill=(190, 225, 255, 46),
               outline=(225, 242, 255, 255), width=sc(10))
    gd.ellipse(box(238, 128, 654, 584), outline=INK + (255,), width=sc(4))
    img.alpha_composite(glass)
    # helmet shine streaks
    line(d, curve_pts((300, 300), (320, 210), (400, 158), (486, 150)),
         (255, 255, 255), 18)
    line(d, curve_pts((300, 300), (320, 210), (400, 158), (486, 150)),
         (205, 232, 255), 8)
    line(d, [(596, 470), (620, 420)], (255, 255, 255), 12)
    # collar ring where helmet meets suit
    d.arc(box(258, 420, 634, 640), start=18, end=162, fill=(150, 168, 200),
          width=sc(30))
    d.arc(box(258, 420, 634, 640), start=18, end=162, fill=INK, width=sc(5))
    circ(d, 300, 540, 14, RED, INK, 4)
    circ(d, 592, 540, 14, TEAL, INK, 4)
    # air hose from collar to backpack
    hose = curve_pts((286, 528), (196, 560), (196, 640), (252, 668))
    line(d, hose, (120, 140, 182), 30)
    line(d, hose, (170, 190, 222), 16)
    for t in (0.18, 0.38, 0.58, 0.78):
        i = int(t * (len(hose) - 1))
        circ(d, hose[i][0], hose[i][1], 15, None, INK, 4)


def draw_ramen(img, d):
    # --- floating cup, lower right, tilted in zero-G ---
    cup = Image.new("RGBA", (sc(420), sc(420)), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cup)
    # cup body (local coords, centre 210,210)
    poly(cd, [(90, 150), (330, 150), (300, 340), (120, 340)], (255, 252, 246),
         INK, 8)
    poly(cd, [(90, 150), (330, 150), (322, 214), (98, 214)], RED)
    # label stripe + little planet logo
    poly(cd, [(104, 252), (316, 252), (308, 292), (112, 292)], TEAL)
    circ(cd, 210, 272, 17, CREAM, INK, 4)
    cd.arc(box(178, 258, 242, 288), start=15, end=165, fill=(255, 214, 120),
           width=sc(7))
    # broth surface
    ell(cd, (82, 118, 338, 182), BROTH, INK, 8)
    ell(cd, (104, 130, 316, 170), (250, 184, 92))
    # noodle swirls on the surface
    for cx, cy, r in [(160, 150, 26), (225, 142, 30), (278, 154, 22)]:
        cd.arc(box(cx - r, cy - r // 2, cx + r, cy + r // 2), start=0, end=330,
               fill=NOODLE, width=sc(9))
    # narutomaki + spring onion on top
    circ(cd, 150, 146, 20, (255, 252, 246), INK, 4)
    cd.arc(box(138, 134, 162, 158), start=0, end=300, fill=PINK, width=sc(6))
    for x, y in [(250, 138), (286, 148), (205, 158)]:
        circ(cd, x, y, 8, (96, 200, 110), INK, 3)
    cup = cup.rotate(-10, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(cup, (sc(600), sc(588)))

    # --- chopsticks lifting a noodle bundle from cup toward the mouth ---
    line(d, [(700, 700), (560, 520)], (146, 92, 52), 13)
    line(d, [(724, 726), (584, 540)], (120, 72, 40), 13)
    line(d, [(700, 700), (560, 520)], (196, 140, 88), 5)
    # noodle bundle hanging off the sticks, swaying weightless
    for k, sway in enumerate((-26, -10, 6, 22)):
        pts = curve_pts((566 + sway, 532), (540 + sway, 620),
                        (600 + sway, 668), (566 + sway, 726))
        line(d, pts, NOODLE, 11)
        line(d, pts, (255, 226, 150), 5)
    # the hero strand: one long noodle curving up into the corgi's mouth
    hero = curve_pts((578, 545), (520, 470), (560, 520), (492, 512))
    hero += curve_pts((492, 512), (470, 508), (458, 506), (449, 504))[1:]
    line(d, hero, NOODLE, 13)
    line(d, hero, (255, 230, 160), 6)
    # a runaway strand escaping upward, curling like a ribbon
    esc = curve_pts((660, 688), (740, 600), (660, 520), (742, 452))
    esc += curve_pts((742, 452), (796, 406), (770, 350), (716, 356))[1:]
    line(d, esc, NOODLE, 11)
    line(d, esc, (255, 226, 150), 5)
    circ(d, 716, 356, 12, NOODLE, INK, 4)

    # --- floating extras: egg half, droplets, onion rings, steam hearts ---
    egg = Image.new("RGBA", (sc(180), sc(180)), (0, 0, 0, 0))
    ed = ImageDraw.Draw(egg)
    ell(ed, (25, 40, 155, 150), (255, 252, 246), INK, 7)
    circ(ed, 90, 96, 34, (250, 178, 52), INK, 5)
    circ(ed, 78, 84, 10, (255, 220, 140))
    egg = egg.rotate(24, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(egg, (sc(770), sc(520)))
    # broth droplets drifting
    for x, y, r in [(640, 470, 13), (700, 420, 9), (812, 452, 11),
                    (596, 596, 10), (872, 620, 12), (520, 640, 8)]:
        circ(d, x, y, r, (250, 184, 92), INK, 4)
        circ(d, x - r // 3, y - r // 3, max(3, r // 3), (255, 240, 210))
    # spring-onion rings
    for x, y in [(618, 396), (856, 520), (560, 700)]:
        circ(d, x, y, 13, None, (96, 200, 110), 8)
    # one broth splat on the outside of the visor -- the slurp got away
    rotated_ellipse(img, 612, 392, 20, 13, -30, (250, 184, 92), INK, 4)
    circ(d, 604, 386, 5, (255, 240, 210))
    # tiny hearts of pure ramen joy near the helmet
    for hx, hy, s in [(676, 250, 16), (716, 196, 12), (640, 180, 10)]:
        circ(d, hx - s // 2, hy, s // 2 + 2, PINK)
        circ(d, hx + s // 2, hy, s // 2 + 2, PINK)
        poly(d, [(hx - s, hy + 2), (hx + s, hy + 2), (hx, hy + s + 8)], PINK)


def draw_foreground(img, d):
    # drifting crumbs / sparkles to sell the float
    for x, y, r in [(150, 250, 6), (120, 760, 7), (920, 830, 6), (860, 120, 5),
                    (210, 920, 6), (700, 940, 5)]:
        star(d, x, y, r * 2.4, (255, 240, 190))
    # soft floor-less shadow blob far below (cabin glow)
    rotated_ellipse(img, 500, 968, 300, 34, 0, (26, 36, 78))


def main():
    img = Image.new("RGBA", (sc(W), sc(H)), (14, 20, 48, 255))
    d = ImageDraw.Draw(img)
    draw_background(img, d)
    d = ImageDraw.Draw(img)
    draw_window(img, d)
    d = ImageDraw.Draw(img)
    draw_foreground(img, d)
    d = ImageDraw.Draw(img)
    draw_corgi(img, d)
    d = ImageDraw.Draw(img)
    draw_ramen(img, d)
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    path = os.environ.get("OUTPUT", "/output/entry.png")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    out.save(path, "PNG", optimize=True)
    print("wrote", path, out.size)


if __name__ == "__main__":
    main()
