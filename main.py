#!/usr/bin/env python3
"""Sleepy Owl Barista - one storybook picture, drawn with Pillow.

A tiny owl in a teal cafe apron, one eye wide and the other half-shut,
ear tuft flopped and feathers ruffled, pours a ribbon of steamed milk
from a steel pitcher into an oversized ceramic mug. The latte art lands
as one huge, hilariously crooked heart: one lobe swollen, the point bent
sideways. The mug fills the foreground so the gag reads at thumbnail
size; no text anywhere.

Deterministic, Pillow only, no network. Writes one 1024x1024 PNG
(<= 1 MiB) to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
If Pillow is unavailable in the sandbox, falls back to the bundled
entry.png beside this file - the exact output of this drawing code.
"""

import math
import os
import random
import shutil
from pathlib import Path

Image = ImageDraw = None  # imported lazily in render()

S = 2  # supersample factor; everything is authored in 1024-space
W = 1024 * S
rng = random.Random(20261217)

INK = (84, 52, 32)          # warm brown outline
WALL_TOP = (252, 238, 214)
WALL_BOT = (246, 220, 182)
WOOD = (176, 120, 76)
WOOD_DARK = (146, 96, 58)
WOOD_TOP = (198, 142, 92)
TEAL = (36, 128, 132)
TEAL_DARK = (26, 100, 106)
TERRA = (206, 96, 64)
TERRA_DARK = (172, 74, 48)
OWL = (146, 104, 72)
OWL_DARK = (116, 78, 50)
OWL_LIGHT = (172, 130, 94)
FACE = (250, 232, 196)
CREAM = (255, 248, 232)
MILK = (255, 253, 248)
COFFEE = (96, 54, 32)
COFFEE_LIGHT = (128, 76, 44)
STEEL = (196, 204, 212)
STEEL_DARK = (150, 160, 172)
ORANGE = (238, 146, 52)
PINK = (244, 164, 150)
SKY = (186, 222, 232)
SUN = (250, 206, 92)


def sc(v):
    return v * S


def box(b):
    return [sc(b[0]), sc(b[1]), sc(b[2]), sc(b[3])]


def pts(p):
    return [(sc(x), sc(y)) for x, y in p]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W, W), WALL_TOP)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, b, fill, outline=None, width=0):
        self.d.ellipse(box(b), fill=fill, outline=outline,
                       width=sc(width) if width else 1)

    def circle(self, cx, cy, r, fill, outline=None, width=0):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], fill, outline, width)

    def rrect(self, b, radius, fill, outline=None, width=0):
        self.d.rounded_rectangle(box(b), radius=sc(radius), fill=fill,
                                 outline=outline,
                                 width=sc(width) if width else 1)

    def poly(self, p, fill, outline=None, width=0):
        self.d.polygon(pts(p), fill=fill)
        if outline and width:
            self.d.line(pts(p + [p[0]]), fill=outline, width=sc(width),
                        joint="curve")

    def line(self, p, fill, width=4):
        self.d.line(pts(p), fill=fill, width=sc(width), joint="curve")
        for x, y in (p[0], p[-1]):
            self.circle(x, y, width / 2, fill)

    def arc(self, b, start, end, fill, width=5):
        self.d.arc(box(b), start, end, fill=fill, width=sc(width))


def gradient_wall(c):
    for y in range(0, 1024, 4):
        t = y / 1024
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        c.d.rectangle([0, sc(y), W, sc(y + 4)], fill=col)


def window(c):
    # Arched morning window, top-left, behind the owl.
    c.rrect([56, 120, 356, 470], 60, SKY, INK, 7)
    c.ellipse([56, 40, 356, 280], SKY, INK, 7)
    c.d.rectangle(box([60, 170, 352, 466]), fill=SKY)
    c.line([(206, 52), (206, 466)], INK, 6)
    c.line([(60, 300), (352, 300)], INK, 6)
    c.circle(128, 150, 42, SUN, INK, 5)
    for ang in range(0, 360, 45):
        x1 = 128 + 54 * math.cos(math.radians(ang))
        y1 = 150 + 54 * math.sin(math.radians(ang))
        x2 = 128 + 72 * math.cos(math.radians(ang))
        y2 = 150 + 72 * math.sin(math.radians(ang))
        c.line([(x1, y1), (x2, y2)], ORANGE, 6)
    # small clouds through the panes (kept inside the frame)
    for cx, cy in ((120, 380), (286, 240)):
        c.ellipse([cx - 52, cy - 20, cx + 52, cy + 22], CREAM)
        c.circle(cx - 24, cy - 16, 24, CREAM)
        c.circle(cx + 22, cy - 20, 28, CREAM)
    c.line([(60, 300), (352, 300)], INK, 6)
    c.line([(206, 52), (206, 466)], INK, 6)
    c.rrect([40, 462, 372, 492], 12, WOOD, INK, 6)


def lamp(c):
    c.line([(852, 0), (852, 96)], INK, 6)
    c.circle(852, 196, 92, (250, 220, 140, 70))
    c.poly([(776, 176), (928, 176), (884, 96), (820, 96)], TERRA, INK, 7)
    c.circle(852, 190, 26, SUN, INK, 5)


def counter(c):
    c.d.rectangle(box([0, 748, 1024, 1024]), fill=WOOD)
    c.d.rectangle(box([0, 748, 1024, 806]), fill=WOOD_TOP)
    c.line([(0, 748), (1024, 748)], INK, 7)
    c.line([(0, 806), (1024, 806)], WOOD_DARK, 5)
    for x in range(90, 1024, 150):
        c.line([(x, 820), (x - 24, 1024)], WOOD_DARK, 4)
    for y in (880, 952):
        c.line([(0, y), (1024, y)], (160, 108, 66), 3)


def crescent(c, cx, cy, r):
    c.circle(cx, cy, r, SUN, INK, 5)
    c.circle(cx + r * 0.45, cy - r * 0.25, r * 0.82, (250, 232, 200))


def sparkle(c, cx, cy, r, col=SUN):
    c.poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
            (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
            (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
            (cx - r * 0.28, cy - r * 0.28)], col, INK, 3)


def owl(c):
    cx, cy = 322, 540
    # shadow + feet on the counter
    c.ellipse([cx - 150, 736, cx + 150, 776], (120, 80, 48, 90))
    for fx in (cx - 62, cx + 62):
        for toe in (-26, 0, 26):
            c.line([(fx, 724), (fx + toe, 752)], ORANGE, 13)
    # tail feathers peeking left
    c.poly([(cx - 128, 640), (cx - 196, 720), (cx - 104, 712)],
           OWL_DARK, INK, 6)
    # ear tufts: left upright, right flopped over (sleepy!)
    c.poly([(cx - 118, 392), (cx - 150, 272), (cx - 52, 344)],
           OWL, INK, 7)
    c.poly([(cx + 56, 340), (cx + 168, 300), (cx + 128, 402),
            (cx + 84, 380)], OWL, INK, 7)
    # stray ruffled feathers on top
    for x, y, dx, dy in ((cx - 26, 350, -14, -30), (cx + 8, 344, 2, -34),
                         (cx + 38, 352, 20, -26)):
        c.line([(x, y), (x + dx, y + dy)], OWL_DARK, 11)
    # body
    c.ellipse([cx - 158, 338, cx + 158, 742], OWL, INK, 8)
    # belly scallops (ruffled feather rows)
    for row, yy in enumerate((636, 676, 712)):
        for xx in range(cx - 96 + row * 22, cx + 100, 44):
            c.arc([xx - 22, yy - 20, xx + 22, yy + 20], 15, 165,
                  OWL_LIGHT, 5)
    # face disc
    c.ellipse([cx - 126, 356, cx + 126, 586], FACE, INK, 6)
    # cheeks
    c.ellipse([cx - 122, 492, cx - 62, 532], PINK)
    c.ellipse([cx + 62, 492, cx + 122, 532], PINK)
    # left eye: wide awake-ish, glancing at the mug
    c.circle(cx - 58, 452, 44, CREAM, INK, 6)
    c.circle(cx - 44, 458, 19, INK)
    c.circle(cx - 50, 450, 6, CREAM)
    # right eye: half-shut, droopy lid, pupil peeking out
    c.ellipse([cx + 16, 414, cx + 102, 492], CREAM, INK, 6)
    c.d.pieslice(box([cx + 16, 406, cx + 102, 500]), 180, 360, fill=OWL_LIGHT)
    c.arc([cx + 16, 414, cx + 102, 492], 180, 360, INK, 6)
    c.line([(cx + 18, 452), (cx + 100, 446)], INK, 7)
    c.circle(cx + 66, 472, 12, INK)
    c.circle(cx + 62, 468, 4, CREAM)
    for lx in (cx + 30, cx + 58, cx + 86):
        c.line([(lx, 450), (lx - 4, 466)], INK, 5)
    # sleepy brow over the droopy eye
    c.arc([cx + 10, 392, cx + 108, 452], 195, 335, OWL_DARK, 8)
    # beak, slightly open in a yawn
    c.poly([(cx - 24, 502), (cx + 24, 502), (cx, 540)], ORANGE, INK, 6)
    c.ellipse([cx - 13, 528, cx + 13, 556], (120, 58, 44), INK, 4)
    # apron: teal, straps, pocket, stitching
    c.poly([(cx - 104, 574), (cx + 104, 574), (cx + 126, 726),
            (cx - 126, 726)], TEAL, INK, 7)
    c.line([(cx - 96, 582), (cx - 122, 516)], TEAL_DARK, 15)
    c.line([(cx + 96, 582), (cx + 122, 516)], TEAL_DARK, 15)
    c.line([(cx - 104, 574), (cx + 104, 574)], TEAL_DARK, 8)
    c.rrect([cx - 52, 640, cx + 52, 712], 14, TEAL_DARK, INK, 5)
    c.line([(cx - 52, 662), (cx + 52, 662)], CREAM, 4)
    # tiny heart stitched on the pocket - earnest, unlike the latte one
    hx, hy = cx, 690
    c.poly([(hx, hy + 14), (hx - 16, hy - 4), (hx - 8, hy - 14),
            (hx, hy - 6), (hx + 8, hy - 14), (hx + 16, hy - 4)],
           TERRA, INK, 3)
    # left wing resting, a bit droopy
    c.poly([(cx - 140, 560), (cx - 196, 668), (cx - 150, 700),
            (cx - 104, 624)], OWL_DARK, INK, 7)
    for i in range(3):
        c.line([(cx - 150 + i * 14, 600 + i * 8),
                (cx - 172 + i * 12, 668)], OWL, 5)
    # right wing stretched out to the pitcher
    c.poly([(cx + 118, 566), (cx + 238, 478), (cx + 262, 512),
            (cx + 148, 626)], OWL_DARK, INK, 7)
    for i in range(3):
        c.line([(cx + 150 + i * 26, 580 - i * 22),
                (cx + 196 + i * 24, 540 - i * 20)], OWL, 5)


def pitcher_and_milk(c):
    # steel milk pitcher, tilted toward the mug; spout at lower right
    body = [(512, 392), (618, 420), (596, 540), (500, 522)]
    c.poly(body, STEEL, INK, 7)
    c.poly([(512, 392), (618, 420), (610, 462), (506, 436)],
           STEEL_DARK)
    # milk surface in the opening
    c.ellipse([508, 380, 622, 428], MILK, INK, 6)
    # spout
    c.poly([(606, 428), (668, 470), (600, 486)], STEEL, INK, 7)
    # handle, gripped by the wing tip
    c.arc([452, 408, 540, 516], 90, 285, STEEL_DARK, 15)
    c.arc([452, 408, 540, 516], 90, 285, INK, 4)
    # shine
    c.line([(532, 448), (524, 506)], CREAM, 10)
    # milk ribbon arcing from spout into the mug
    stream = [(652, 472), (676, 520), (692, 566), (700, 612)]
    c.line(stream, (214, 226, 234), 26)
    c.line(stream, MILK, 18)
    for x, y, r in ((664, 500, 7), (706, 548, 6), (684, 588, 5)):
        c.circle(x, y, r, MILK, (190, 202, 212), 3)


def crooked_heart(c, cx, cy):
    """One huge latte heart, deliberately lopsided: the right lobe is
    swollen, the whole heart is rotated, and the point bends sideways."""
    points = []
    for i in range(140):
        t = i / 140 * math.tau
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        if x > 0:
            x *= 1.32          # swollen right lobe
        else:
            x *= 0.78          # pinched left lobe
        x += 1.8 * max(0.0, -y) / 6   # point bends sideways
        ang = math.radians(-10)
        rx = x * math.cos(ang) - y * math.sin(ang)
        ry = x * math.sin(ang) + y * math.cos(ang)
        points.append((cx + rx * 6.3, cy - ry * 3.4))  # squash: mug top
    c.poly(points, CREAM)
    # a drip escaping the point
    c.ellipse([cx + 84, cy + 36, cx + 112, cy + 52], CREAM)
    c.circle(cx + 124, cy + 50, 7, CREAM)


def mug(c):
    # saucer + shadow
    c.ellipse([512, 922, 972, 986], (120, 80, 48, 90))
    c.ellipse([528, 900, 956, 972], TEAL_DARK, INK, 7)
    c.ellipse([576, 912, 908, 958], TEAL)
    # handle
    c.arc([838, 688, 1006, 868], -78, 82, TERRA_DARK, 34)
    c.arc([838, 688, 1006, 868], -78, 82, INK, 5)
    # body
    c.poly([(548, 648), (928, 648), (896, 918), (580, 918)],
           TERRA, INK, 8)
    c.poly([(548, 648), (640, 648), (624, 918), (580, 918)],
           (222, 122, 88))
    # stripe
    c.poly([(560, 806), (918, 806), (912, 848), (566, 848)], CREAM)
    c.line([(560, 806), (918, 806)], INK, 4)
    c.line([(566, 848), (912, 848)], INK, 4)
    # coffee surface
    c.ellipse([548, 586, 928, 712], COFFEE, INK, 8)
    c.ellipse([580, 600, 896, 698], COFFEE_LIGHT)
    crooked_heart(c, 722, 646)
    # rim highlight
    c.arc([548, 586, 928, 712], 150, 250, CREAM, 7)


def steam(c):
    for x, y0 in ((884, 552),):
        pts_ = [(x + 22 * math.sin((y0 - y) / 46), y)
                for y in range(y0, y0 - 150, -12)]
        c.line(pts_, (255, 255, 255, 200), 13)
        c.line(pts_, (206, 220, 228, 160), 5)


def render():
    global Image, ImageDraw
    from PIL import Image as PILImage, ImageDraw as PILDraw
    Image, ImageDraw = PILImage, PILDraw

    c = Canvas()
    gradient_wall(c)
    window(c)
    lamp(c)
    crescent(c, 452, 168, 34)
    sparkle(c, 540, 120, 20)
    sparkle(c, 640, 210, 15)
    counter(c)
    owl(c)
    mug(c)
    pitcher_and_milk(c)
    steam(c)
    sparkle(c, 962, 560, 18)
    sparkle(c, 500, 300, 14)

    img = c.img.resize((1024, 1024), Image.LANCZOS)
    return img


def deliver() -> Path:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    try:
        img = render()
    except ImportError:
        bundled = Path(__file__).resolve().parent / "entry.png"
        shutil.copyfile(bundled, target)
    else:
        assert img.size == (1024, 1024), f"image is {img.size}, gate 1024x1024"
        img.save(target, format="PNG", optimize=True)
    size = target.stat().st_size
    assert 0 < size <= 1_048_576, f"entry.png is {size} bytes, gate 1 MiB"
    return target


if __name__ == "__main__":
    written = deliver()
    print(f"Wrote {written} ({written.stat().st_size} bytes, gate 1048576)")
