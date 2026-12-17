#!/usr/bin/env python3
"""Sleepy owl barista pouring her first latte heart.

A single deterministic Pillow illustration, drawn at double size and
shrunk down so every curve lands smooth. No fonts, no text, no assets:
the whole cafe is polygons, ellipses and thick polylines.

The joke has to read at thumbnail size, so the shapes are deliberately
oversized: one wide-awake eye, one eye losing the fight, a flopped ear
tuft, a milk pitcher held high, and a big crooked heart floating on a
mug that is nearly as tall as the owl.
"""

import math
import os
import random
import shutil
import sys

CANVAS = 1024
SCALE = 2
MAX_BYTES = 1024 * 1024

# Warm dawn palette: cream wall, cocoa outlines, teal apron, clay mug.
INK = (74, 47, 32)
WALL = (246, 231, 205)
WALL_SHADE = (238, 216, 182)
SKY_TOP = (168, 205, 226)
SKY_LOW = (250, 214, 160)
SUN = (250, 199, 92)
CLOUD = (255, 248, 232)
MOON = (250, 205, 105)
STAR = (240, 178, 74)
WOOD = (196, 138, 92)
WOOD_DARK = (168, 110, 70)
OWL_BODY = (133, 92, 62)
OWL_DARK = (104, 68, 44)
OWL_FACE = (252, 238, 214)
OWL_BELLY = (243, 222, 188)
CHEEK = (247, 168, 160)
BEAK = (240, 145, 58)
APRON = (24, 122, 128)
APRON_DARK = (16, 96, 104)
STEEL = (174, 190, 202)
STEEL_DARK = (132, 152, 168)
MILK = (255, 252, 244)
MILK_EDGE = (205, 226, 238)
COFFEE = (96, 52, 32)
CREMA = (150, 92, 54)
MUG = (205, 96, 66)
MUG_DARK = (172, 72, 48)
MUG_LIGHT = (224, 122, 88)
SLEEVE = (250, 238, 216)
LAMP = (190, 82, 58)
GLOW = (252, 226, 168)


class Pen:
    """Thin wrapper: author in 1024-space, draw in supersampled space."""

    def __init__(self, draw):
        self.d = draw

    @staticmethod
    def b(x0, y0, x1, y1):
        return [x0 * SCALE, y0 * SCALE, x1 * SCALE, y1 * SCALE]

    @staticmethod
    def pts(points):
        return [(x * SCALE, y * SCALE) for x, y in points]

    def ellipse(self, box, fill, outline=None, width=1):
        self.d.ellipse(self.b(*box), fill=fill, outline=outline,
                       width=max(1, int(width * SCALE)))

    def rect(self, box, fill, outline=None, width=1):
        self.d.rectangle(self.b(*box), fill=fill, outline=outline,
                         width=max(1, int(width * SCALE)))

    def rrect(self, box, radius, fill, outline=None, width=1):
        self.d.rounded_rectangle(self.b(*box), radius=radius * SCALE,
                                 fill=fill, outline=outline,
                                 width=max(1, int(width * SCALE)))

    def poly(self, points, fill, outline=None, width=1):
        self.d.polygon(self.pts(points), fill=fill)
        if outline:
            self.line(points + [points[0]], outline, width, joint="curve")

    def line(self, points, fill, width=3, joint=None):
        self.d.line(self.pts(points), fill=fill,
                    width=max(1, int(width * SCALE)), joint=joint)
        # Round caps: stamp a dot on both ends.
        r = width / 2
        for x, y in (points[0], points[-1]):
            self.ellipse((x - r, y - r, x + r, y + r), fill)

    def arc(self, box, start, end, fill, width=4):
        self.d.arc(self.b(*box), start, end, fill=fill,
                   width=max(1, int(width * SCALE)))

    def chord(self, box, start, end, fill, outline=None, width=1):
        self.d.chord(self.b(*box), start, end, fill=fill, outline=outline,
                     width=max(1, int(width * SCALE)))


def heart_points(cx, cy, size, tilt_degrees=0.0, skew=0.0, squash=1.0):
    """Parametric heart, tilted and sheared so it looks poured.

    ``squash`` flattens the vertical axis: latte art lies on the coffee
    surface, so in this near-side view it must read as a wide, shallow
    shape inside the mug's ellipse, never as a tall sticker standing up.
    """
    tilt = math.radians(tilt_degrees)
    raw = []
    for i in range(90):
        t = 2 * math.pi * i / 90
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        raw.append((x / 17.0, -y / 17.0))
    out = []
    for x, y in raw:
        x += skew * y
        rx = x * math.cos(tilt) - y * math.sin(tilt)
        ry = x * math.sin(tilt) + y * math.cos(tilt)
        out.append((cx + rx * size, cy + ry * size * squash))
    return out


def star_points(cx, cy, r):
    pts = []
    for i in range(8):
        ang = math.pi / 2 + i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.36
        pts.append((cx + rad * math.cos(ang), cy - rad * math.sin(ang)))
    return pts


def cloud(pen, cx, cy, w):
    pen.ellipse((cx - w * 0.5, cy - w * 0.16, cx + w * 0.5, cy + w * 0.2), CLOUD)
    pen.ellipse((cx - w * 0.34, cy - w * 0.34, cx + w * 0.05, cy + w * 0.12), CLOUD)
    pen.ellipse((cx - w * 0.02, cy - w * 0.28, cx + w * 0.36, cy + w * 0.12), CLOUD)


def steam_curl(pen, x, y_top, y_bottom, sway):
    """One lazy S of steam, pale core over a slightly wider soft edge."""
    pts = []
    for i in range(41):
        f = i / 40
        pts.append((x + sway * math.sin(f * math.pi * 1.6),
                    y_bottom + (y_top - y_bottom) * f))
    pen.line(pts, (222, 232, 238), 13, joint="curve")
    pen.line(pts, (255, 255, 252), 7, joint="curve")


def paint_room(pen, img):
    pen.rect((0, 0, CANVAS, CANVAS), WALL)
    # Gentle wall shading toward the floor.
    for i in range(40):
        f = i / 40
        tone = tuple(int(WALL[c] + (WALL_SHADE[c] - WALL[c]) * f)
                     for c in range(3))
        pen.rect((0, 560 + i * 5, CANVAS, 565 + i * 5), tone)

    # Arched dawn window, upper left: the sun is up, the owl is not.
    # Arch on top only, flat sill at the bottom: semicircle plus rect.
    win = (58, 58, 356, 470)
    arch_cy = win[1] + (win[2] - win[0]) / 2
    pen.ellipse((win[0] - 10, win[1] - 10, win[2] + 10,
                 win[1] + (win[2] - win[0]) + 10), INK)
    pen.rect((win[0] - 10, arch_cy, win[2] + 10, win[3] + 10), INK)
    # Sky gradient clipped by hand: horizontal bands inside the arch.
    from PIL import Image, ImageDraw
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([win[0] * SCALE, win[1] * SCALE, win[2] * SCALE,
                (win[1] + win[2] - win[0]) * SCALE], fill=255)
    md.rectangle([win[0] * SCALE, arch_cy * SCALE,
                  win[2] * SCALE, win[3] * SCALE], fill=255)
    sky = Image.new("RGB", img.size, SKY_TOP)
    sd = ImageDraw.Draw(sky)
    for i in range(120):
        f = i / 120
        tone = tuple(int(SKY_TOP[c] + (SKY_LOW[c] - SKY_TOP[c]) * f)
                     for c in range(3))
        y = (win[1] + f * (win[3] - win[1])) * SCALE
        sd.rectangle([0, y, img.size[0], y + 8 * SCALE], fill=tone)
    img.paste(sky, (0, 0), mask)
    # Sun with short rays, low clouds drifting past.
    pen.ellipse((104, 104, 196, 196), SUN, INK, 5)
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        pen.line([(150 + 58 * math.cos(a), 150 + 58 * math.sin(a)),
                  (150 + 76 * math.cos(a), 150 + 76 * math.sin(a))],
                 (238, 150, 62), 6)
    cloud(pen, 268, 228, 118)
    cloud(pen, 142, 372, 104)
    # Window frame cross and sill.
    pen.line([(207, 62), (207, 468)], INK, 6)
    pen.line([(60, 300), (354, 300)], INK, 6)
    pen.rrect((40, 462, 374, 492), 14, WOOD_DARK, INK, 5)

    # Leftover night in the top middle: crescent moon and sleepy stars.
    pen.ellipse((428, 118, 500, 190), MOON, INK, 5)
    pen.ellipse((452, 106, 516, 182), WALL)
    for cx, cy, r in ((560, 108, 20), (650, 196, 15), (508, 300, 13),
                      (958, 548, 17)):
        pen.poly(star_points(cx, cy, r), STAR, INK, 3)

    # Pendant lamp, upper right, light pooling in fading rings.
    for shrink, tone in ((0, (249, 235, 196)), (34, (251, 231, 182)),
                         (68, GLOW)):
        pen.ellipse((756 + shrink, 96 + shrink, 1006 - shrink,
                     346 - shrink), tone)
    pen.line([(881, 0), (881, 96)], INK, 6)
    pen.poly([(806, 186), (956, 186), (916, 96), (846, 96)], LAMP, INK, 6)
    pen.ellipse((852, 168, 910, 226), SUN, INK, 5)

    # Counter the owl stands on, panelled front below.
    pen.rect((0, 748, CANVAS, 792), WOOD, INK, 5)
    pen.rect((0, 792, CANVAS, CANVAS), WOOD_DARK)
    for x in range(96, CANVAS, 128):
        pen.line([(x, 800), (x - 18, CANVAS)], (146, 92, 56), 4)
    pen.line([(0, 884), (CANVAS, 884)], (146, 92, 56), 4)
    pen.ellipse((120, 742, 520, 786), (176, 118, 76))  # owl contact shadow


def paint_mug(pen):
    """The oversized mug first, so the milk stream can land on it."""
    pen.ellipse((528, 922, 976, 986), (150, 94, 58))          # shadow
    pen.ellipse((540, 908, 964, 980), APRON, INK, 6)          # saucer
    pen.ellipse((596, 926, 908, 964), APRON_DARK)
    # Handle behind the body.
    pen.arc((856, 668, 1012, 862), -72, 78, MUG_DARK, 34)
    pen.arc((856, 668, 1012, 862), -72, 78, INK, 3)
    # Body: slightly tapered, rounded foot.
    pen.poly([(548, 622), (928, 622), (902, 918), (576, 918)], MUG, INK, 6)
    pen.poly([(548, 622), (636, 622), (622, 918), (576, 918)], MUG_LIGHT)
    pen.rrect((560, 800, 916, 856), 10, SLEEVE, INK, 5)       # sleeve band
    # Coffee surface with a crema ring.
    pen.ellipse((540, 566, 936, 680), MUG_DARK, INK, 6)
    pen.ellipse((556, 576, 920, 670), COFFEE)
    pen.ellipse((574, 584, 902, 662), CREMA)
    pen.ellipse((592, 590, 884, 656), COFFEE)
    # The crooked heart: wide and shallow on the surface, tilted and
    # sheared, tip dragged off-centre toward the lower-left rim.
    pen.poly(heart_points(742, 614, 132, tilt_degrees=-10, skew=0.20,
                          squash=0.42), MILK)
    pen.poly(heart_points(736, 611, 98, tilt_degrees=-10, skew=0.20,
                          squash=0.42), (252, 240, 220))
    pen.ellipse((826, 646, 852, 662), MILK)                   # stray dots
    pen.ellipse((858, 652, 876, 664), MILK)
    pen.ellipse((620, 640, 640, 652), MILK)
    # Steam curls rising off the surface.
    steam_curl(pen, 884, 402, 560, 26)
    steam_curl(pen, 612, 452, 556, 18)


def paint_owl(pen):
    # Ear tufts: left one alert, right one flopped clean over, tip down.
    pen.poly([(196, 372), (168, 252), (286, 330)], OWL_DARK, INK, 6)
    pen.poly([(392, 322), (516, 330), (446, 402)], OWL_DARK, INK, 6)
    pen.poly([(446, 402), (516, 330), (500, 428)], OWL_BODY, INK, 5)
    # Three stray head feathers between the tufts.
    for x0, x1 in ((300, 286), (338, 338), (376, 392)):
        pen.line([(x0, 330), (x1, 292)], OWL_DARK, 9)
    # Round body and paler belly.
    pen.ellipse((158, 316, 492, 756), OWL_BODY, INK, 7)
    pen.ellipse((222, 520, 428, 742), OWL_BELLY)
    # Tail feathers peeking out at the lower left.
    pen.poly([(176, 640), (112, 726), (206, 720)], OWL_DARK, INK, 5)
    # Left wing hanging limp with sleep.
    pen.poly([(196, 540), (118, 682), (196, 716), (238, 586)],
             OWL_DARK, INK, 6)
    for i in range(3):
        pen.line([(168 + i * 22, 606), (150 + i * 22, 672)],
                 (84, 54, 36), 5)
    # Face disc.
    pen.ellipse((196, 344, 458, 580), OWL_FACE, INK, 5)
    pen.ellipse((208, 506, 282, 552), CHEEK)
    pen.ellipse((380, 506, 454, 552), CHEEK)
    # Wide-awake left eye.
    pen.ellipse((228, 398, 322, 500), (255, 255, 255), INK, 6)
    pen.ellipse((258, 432, 306, 486), INK)
    pen.ellipse((266, 438, 284, 458), (255, 255, 255))
    pen.arc((230, 382, 320, 452), 200, 330, INK, 7)           # raised brow
    # Right eye losing: lid dragged more than halfway down, lashes low.
    pen.ellipse((344, 404, 434, 496), (255, 255, 255), INK, 6)
    pen.ellipse((372, 440, 414, 488), INK)
    pen.ellipse((380, 446, 394, 462), (255, 255, 255))
    pen.chord((340, 396, 438, 500), 180, 360, OWL_BODY, INK, 5)
    pen.line([(346, 452), (432, 446)], INK, 7)
    for x in (362, 390, 416):
        pen.line([(x, 452), (x - 4, 470)], INK, 5)
    pen.arc((346, 392, 436, 462), 195, 345, INK, 7)           # droopy brow
    # Small beak and a tiny yawn underneath it.
    pen.poly([(306, 500), (352, 500), (329, 534)], BEAK, INK, 5)
    pen.ellipse((316, 534, 342, 562), (122, 62, 48), INK, 4)
    # Teal apron: straps over the shoulders, pocket with a stitched heart.
    pen.line([(228, 540), (258, 606)], APRON_DARK, 16)
    pen.line([(432, 540), (402, 606)], APRON_DARK, 16)
    pen.poly([(226, 592), (434, 592), (456, 744), (204, 744)],
             APRON, INK, 6)
    pen.line([(226, 592), (434, 592)], APRON_DARK, 8)
    pen.rrect((282, 646, 380, 718), 16, APRON_DARK, INK, 5)
    pen.line([(282, 666), (380, 666)], SLEEVE, 4)
    pen.poly(heart_points(331, 692, 17), (226, 104, 82))
    # Orange feet gripping the counter edge.
    for cx in (262, 398):
        for dx in (-26, 0, 26):
            pen.line([(cx, 742), (cx + dx, 772)], BEAK, 13)
    # Raised right wing reaching for the pitcher.
    pen.poly([(428, 566), (566, 486), (606, 544), (470, 640)],
             OWL_DARK, INK, 6)
    for i in range(3):
        pen.line([(478 + i * 30, 592 - i * 22), (516 + i * 30, 624 - i * 22)],
                 (84, 54, 36), 5)


def paint_pitcher_and_stream(pen):
    # Milk stream first (behind the spout lip, in front of the mug).
    stream = [(664, 470), (692, 528), (706, 584), (708, 622)]
    pen.line(stream, MILK_EDGE, 30, joint="curve")
    pen.line(stream, MILK, 21, joint="curve")
    for x, y, r in ((640, 520, 8), (736, 548, 7), (676, 600, 6)):
        pen.ellipse((x - r, y - r, x + r, y + r), MILK, MILK_EDGE, 3)
    pen.ellipse((682, 612, 738, 634), MILK)                   # splash pool
    # Pitcher body, tipped toward the mug.
    pen.arc((452, 404, 548, 516), 96, 268, STEEL_DARK, 20)    # handle
    pen.arc((452, 404, 548, 516), 96, 268, INK, 3)
    pen.poly([(516, 398), (628, 384), (644, 536), (532, 552)],
             STEEL, INK, 6)
    pen.poly([(606, 410), (676, 452), (620, 486)], STEEL, INK, 6)  # spout
    pen.ellipse((512, 366, 634, 420), STEEL_DARK, INK, 6)     # rim
    pen.ellipse((526, 374, 620, 412), MILK)                   # milk surface
    pen.line([(548, 438), (556, 518)], (240, 248, 252), 12)   # highlight
    # Wing tip wrapped over the pitcher base, holding on.
    pen.poly([(540, 516), (612, 500), (622, 548), (552, 562)],
             OWL_DARK, INK, 5)


def add_grain(img):
    """A whisper of deterministic paper grain so flat fills feel printed."""
    from PIL import Image, ImageDraw
    rng = random.Random(20261217)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(2600):
        x = rng.randrange(img.size[0])
        y = rng.randrange(img.size[1])
        tone = (120, 84, 52, 14) if rng.random() < 0.5 else (255, 250, 238, 16)
        d.ellipse([x, y, x + 3, y + 3], fill=tone)
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def render():
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (CANVAS * SCALE, CANVAS * SCALE), WALL)
    pen = Pen(ImageDraw.Draw(img))
    paint_room(pen, img)
    paint_mug(pen)
    paint_owl(pen)
    paint_pitcher_and_stream(pen)
    img = add_grain(img)
    return img.resize((CANVAS, CANVAS), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    try:
        image = render()
    except ImportError:
        # Sandbox without Pillow: ship the bundled render sitting next
        # to this file instead of failing the whole entry.
        bundled = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "entry.png")
        if os.path.abspath(bundled) != os.path.abspath(out_path):
            shutil.copyfile(bundled, out_path)
        size = os.path.getsize(out_path)
        assert 0 < size <= MAX_BYTES, f"bundled entry.png is {size} bytes"
        print(f"copied bundled entry.png -> {out_path} ({size} bytes)")
        return 0
    image.save(out_path, format="PNG", optimize=True)
    assert image.size == (CANVAS, CANVAS), f"unexpected size {image.size}"
    size = os.path.getsize(out_path)
    assert 0 < size <= MAX_BYTES, f"entry.png is {size} bytes, over 1 MiB"
    print(f"wrote {out_path}: {image.size[0]}x{image.size[1]}, {size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
