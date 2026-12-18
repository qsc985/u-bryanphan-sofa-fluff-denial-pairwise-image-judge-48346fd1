#!/usr/bin/env python3
"""Sofa Fluff Denial — a pure-stdlib editorial-cartoon PNG.

A golden retriever sits proudly in the wreckage of an exploded sofa cushion,
fluff everywhere, halo on, eyes sliding away. Innocent. Obviously.
No Pillow, no fonts: own canvas + own PNG encoder (zlib/struct).
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
rng = random.Random(48346)

# palette
INK = (74, 48, 38)
WALL_TOP = (253, 238, 205)
WALL_BOT = (246, 205, 160)
FLOOR = (176, 116, 72)
FLOOR_D = (146, 90, 54)
RUG = (178, 62, 62)
RUG_IN = (226, 154, 92)
SOFA = (52, 128, 128)
SOFA_D = (36, 98, 102)
SOFA_L = (86, 162, 158)
CUSHION = (238, 178, 76)
FLUFF = (255, 253, 248)
FLUFF_SH = (216, 222, 232)
GOLD = (232, 164, 62)
GOLD_D = (196, 122, 40)
GOLD_L = (250, 205, 110)
CREAM = (255, 238, 205)
NOSE = (52, 38, 36)
PINK = (242, 150, 150)
HALO = (250, 196, 44)

px = bytearray(W * H * 3)


def blend(x, y, color, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = int(px[i] * (1 - a) + color[0] * a)
        px[i + 1] = int(px[i + 1] * (1 - a) + color[1] * a)
        px[i + 2] = int(px[i + 2] * (1 - a) + color[2] * a)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = color


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = base + x * 3
            px[i], px[i + 1], px[i + 2] = color


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(max(0, int(cx - dx)), min(W, int(cx + dx) + 1)):
            if alpha >= 1.0:
                put(x, y, color)
            else:
                blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                if alpha >= 1.0:
                    put(x, y, color)
                else:
                    blend(x, y, color, alpha)


def line(x1, y1, x2, y2, width, color, alpha=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for s in range(steps + 1):
        t = s / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color, alpha)


def polyline(points, width, color, alpha=1.0):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], width, color, alpha)


def arc(cx, cy, rx, ry, a0, a1, width, color):
    steps = 60
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * s / steps),
            cy + ry * math.sin(a0 + (a1 - a0) * s / steps)) for s in range(steps + 1)]
    polyline(pts, width, color)


def rounded(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color)


def outlined_ellipse(cx, cy, rx, ry, color, ow=6):
    ellipse(cx, cy, rx + ow, ry + ow, INK)
    ellipse(cx, cy, rx, ry, color)


def cloud(cx, cy, scale, seed=0):
    """A puff of cushion fluff: shadowed white blobs with a soft ink edge."""
    r = random.Random(seed)
    blobs = [(0, 0, 46), (-42, 10, 34), (42, 12, 36), (-20, -22, 32),
             (24, -20, 30), (0, 22, 36), (-58, 26, 22), (60, 28, 24)]
    for dx, dy, rad in blobs:  # ink silhouette, slightly low
        circle(cx + dx * scale, cy + dy * scale + 4 * scale, (rad + 5) * scale, INK)
    for dx, dy, rad in blobs:
        circle(cx + dx * scale, cy + dy * scale, rad * scale, FLUFF)
    for dx, dy, rad in blobs[1:4]:  # cool shading low on the puff
        ellipse(cx + dx * scale, cy + (dy + rad * 0.45) * scale,
                rad * 0.62 * scale, rad * 0.34 * scale, FLUFF_SH, 0.55)
    for _ in range(4):  # stray wisps
        a = r.uniform(0, math.tau)
        d = r.uniform(55, 80) * scale
        circle(cx + d * math.cos(a), cy + d * math.sin(a) * 0.7,
               r.uniform(5, 11) * scale, FLUFF)


def sparkle(cx, cy, s, color=HALO):
    polygon([(cx, cy - s), (cx + s * 0.22, cy - s * 0.22), (cx + s, cy),
             (cx + s * 0.22, cy + s * 0.22), (cx, cy + s),
             (cx - s * 0.22, cy + s * 0.22), (cx - s, cy),
             (cx - s * 0.22, cy - s * 0.22)], color)


def room():
    for y in range(H):  # warm wall gradient
        t = y / 700 if y < 700 else 1
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * min(1, t)) for i in range(3))
        rect(0, y, W, y + 1, c)
    rect(0, 700, W, H, FLOOR)
    for i, y in enumerate(range(730, H, 58)):  # floorboards
        rect(0, y, W, y + 5, FLOOR_D)
        for x in range((i * 173) % 300, W, 300):
            rect(x, y - 53, x + 5, y, FLOOR_D)
    rect(0, 688, W, 706, (255, 244, 220))  # skirting
    # crooked picture frame (the explosion knocked it)
    polygon([(96, 120), (300, 92), (322, 268), (118, 300)], INK)
    polygon([(112, 134), (288, 110), (306, 254), (130, 282)], (190, 224, 238))
    circle(240, 168, 30, (250, 206, 84))
    polygon([(128, 280), (200, 196), (252, 252), (282, 214), (304, 250)], (110, 176, 120))
    # tilted lamp, right
    line(902, 700, 884, 430, 12, INK)
    polygon([(826, 452), (856, 330), (934, 344), (952, 470)], INK)
    polygon([(838, 444), (864, 346), (924, 358), (938, 456)], (250, 214, 130))
    ellipse(902, 706, 58, 14, INK)
    # rug
    ellipse(512, 862, 448, 132, INK)
    ellipse(512, 862, 440, 125, RUG)
    ellipse(512, 862, 368, 96, RUG_IN)
    ellipse(512, 862, 300, 72, RUG)


def sofa():
    ellipse(512, 742, 470, 42, (90, 50, 30), 0.35)  # shadow
    rounded(118, 330, 906, 640, 70, INK)
    rounded(126, 338, 898, 632, 64, SOFA)
    rounded(150, 362, 500, 560, 44, SOFA_L)   # left back cushion
    rounded(524, 362, 874, 560, 44, SOFA_L)   # right back cushion
    for x in (325, 699):  # tuft buttons
        for y in (420, 500):
            circle(x, y, 9, SOFA_D)
    # seat cushions
    rounded(170, 540, 500, 660, 36, INK)
    rounded(178, 548, 492, 652, 32, (66, 146, 144))
    rounded(524, 540, 854, 660, 36, INK)
    rounded(532, 548, 846, 652, 32, (66, 146, 144))
    # arms
    rounded(84, 452, 226, 700, 56, INK)
    rounded(94, 462, 216, 690, 48, SOFA)
    ellipse(155, 486, 56, 30, SOFA_L)
    rounded(798, 452, 940, 700, 56, INK)
    rounded(808, 462, 930, 690, 48, SOFA)
    ellipse(869, 486, 56, 30, SOFA_L)
    rect(150, 690, 180, 742, INK)
    rect(844, 690, 874, 742, INK)
    # THE wound: right seat cushion torn wide open, dark guts, fluff erupting
    polygon([(600, 566), (700, 540), (806, 574), (788, 640), (668, 652), (596, 620)], INK)
    polygon([(614, 574), (700, 554), (788, 580), (774, 630), (672, 640), (612, 614)],
             (30, 62, 66))
    for x0, y0, x1, y1 in ((620, 580, 664, 606), (760, 578, 720, 610), (690, 556, 694, 600)):
        line(x0, y0, x1, y1, 7, FLUFF)  # torn fabric teeth
    # a spring escaping
    pts = [(700 + 26 * math.sin(t * 2.4), 600 - t * 16) for t in range(9)]
    polyline(pts, 7, (150, 156, 168))
    # torn fabric flap flipped back over the arm, so the wound reads at a glance
    polygon([(788, 560), (884, 596), (862, 664), (776, 634)], INK)
    polygon([(796, 572), (868, 602), (852, 650), (786, 626)], SOFA_D)
    cloud(712, 508, 1.2, seed=11)   # eruption
    cloud(816, 436, 0.8, seed=12)
    cloud(596, 448, 0.62, seed=13)
    # throw pillow, bitten corner, slumped on the left seat
    polygon([(210, 470), (330, 440), (356, 556), (236, 592), (196, 540)], INK)
    polygon([(222, 478), (322, 452), (342, 548), (240, 578), (210, 536)], CUSHION)
    cloud(222, 492, 0.42, seed=14)


def dog():
    ellipse(512, 884, 270, 40, (90, 30, 30), 0.30)  # shadow
    # tail wagging behind, right side — guilt has a metronome
    tail = [(648, 812), (742, 800), (818, 752), (852, 688)]
    polyline(tail, 56, INK)
    polyline(tail, 44, GOLD)
    polyline([(818, 752), (852, 688)], 30, GOLD_L)
    for a in (-0.5, 0.0, 0.5):  # wag arcs
        arc(880, 640, 60, 60, 2.6 + a, 3.4 + a, 7, INK)
    # haunches + proud chest
    outlined_ellipse(512, 736, 196, 158, GOLD, 7)
    outlined_ellipse(512, 624, 152, 178, GOLD, 7)
    ellipse(512, 656, 98, 138, CREAM)             # chest fluff
    for i in range(5):                            # chest zigzag fur
        y = 560 + i * 44
        polyline([(462, y), (512, y + 26), (562, y)], 9, (240, 214, 168))
    # planted front leg (left) — ramrod straight, very dignified
    rounded(414, 640, 478, 856, 30, INK)
    rounded(422, 648, 470, 848, 24, GOLD)
    outlined_ellipse(446, 862, 52, 30, GOLD_L, 6)
    for dx in (-18, 0, 18):
        line(446 + dx, 846, 446 + dx, 868, 6, GOLD_D)
    # (raised paw is drawn after the head so the ear can't hide the denial)
    # hind paws splayed
    outlined_ellipse(338, 868, 72, 36, GOLD_L, 6)
    outlined_ellipse(686, 868, 72, 36, GOLD_L, 6)
    for cx in (338, 686):
        for dx in (-26, 0, 26):
            line(cx + dx, 850, cx + dx, 876, 6, GOLD_D)
    # ears: long golden curtains of innocence
    for side in (-1, 1):
        pts = [(512 + side * 118, 300), (512 + side * 168, 380),
               (512 + side * 162, 492), (512 + side * 108, 540)]
        polyline(pts, 96, INK)
        polyline(pts, 82, GOLD_D)
        polyline([(512 + side * 128, 330), (512 + side * 156, 420),
                  (512 + side * 140, 500)], 34, GOLD)
    # head, held HIGH
    outlined_ellipse(512, 392, 148, 130, GOLD, 7)
    ellipse(512, 330, 104, 62, GOLD_L, 0.65)      # forehead sheen
    # muzzle
    outlined_ellipse(512, 458, 88, 62, CREAM, 6)
    outlined_ellipse(512, 430, 34, 24, NOSE, 4)
    ellipse(500, 422, 11, 7, (255, 255, 255), 0.75)
    line(512, 454, 512, 474, 7, INK)
    arc(488, 468, 26, 18, 0.15 * math.pi, 0.85 * math.pi, 7, INK)   # smug little mouth
    arc(536, 468, 26, 18, 0.15 * math.pi, 0.85 * math.pi, 7, INK)
    circle(414, 452, 20, PINK, 0.55)              # blush — caught, but cute
    circle(610, 452, 20, PINK, 0.55)
    # eyes sliding away to the left: has never seen a sofa in his life
    for cx in (452, 572):
        outlined_ellipse(cx, 372, 30, 34, (255, 255, 255), 5)
        circle(cx - 14, 362, 14, NOSE)            # pupils up-and-away
        circle(cx - 18, 356, 5, (255, 255, 255))
        arc(cx, 372, 34, 38, math.pi * 1.08, math.pi * 1.72, 8, INK)  # upper lid
    arc(452, 318, 34, 20, math.pi * 1.15, math.pi * 1.85, 9, GOLD_D)  # raised brows
    arc(572, 318, 34, 20, math.pi * 1.15, math.pi * 1.85, 9, GOLD_D)
    # raised paw (right), clear of the ear: the universal "wasn't me" wave
    line(612, 626, 738, 506, 78, INK)
    line(612, 626, 738, 506, 64, GOLD)
    outlined_ellipse(762, 466, 48, 56, GOLD_L, 6)
    ellipse(762, 482, 25, 19, PINK)               # paw pad
    for dx, dy in ((-32, -36), (0, -48), (32, -36)):
        circle(762 + dx, 466 + dy, 14, GOLD_L)
        circle(762 + dx, 466 + dy, 6, PINK)
    for r in (92, 124):                           # denial motion arcs
        arc(762, 466, r, r, -2.6, -1.15, 8, INK)
    # evidence worn as a hat + one puff on the nose
    cloud(424, 276, 0.55, seed=21)
    cloud(560, 432, 0.20, seed=22)
    cloud(640, 520, 0.34, seed=23)                # fluff stuck to the ear
    # halo, slightly crooked
    pts = [(512 + 96 * math.cos(t), 196 + 24 * math.sin(t) + 14 * math.cos(t))
           for t in [i * math.tau / 72 for i in range(73)]]
    polyline(pts, 17, INK)
    polyline(pts, 11, HALO)
    sparkle(372, 196, 26)
    sparkle(660, 168, 20)
    sparkle(628, 262, 15)


def fluff_everywhere():
    # airborne drift
    for cx, cy, s, seed in ((180, 250, 0.7, 31), (330, 150, 0.5, 32),
                            (856, 220, 0.66, 33), (742, 120, 0.45, 34),
                            (120, 420, 0.5, 35), (916, 560, 0.55, 36),
                            (262, 356, 0.4, 37)):
        cloud(cx, cy, s, seed=seed)
    # floor piles the dog is sitting in, king of the wreckage
    for cx, cy, s, seed in ((196, 838, 1.0, 41), (828, 846, 1.05, 42),
                            (512, 922, 1.15, 43), (330, 916, 0.8, 44),
                            (700, 922, 0.82, 45), (128, 742, 0.62, 46),
                            (902, 740, 0.6, 47)):
        cloud(cx, cy, s, seed=seed)
    # lone drifting wisps
    for _ in range(46):
        x = rng.uniform(40, 984)
        y = rng.uniform(60, 940)
        circle(x, y, rng.uniform(4, 10), FLUFF, 0.9)
    # the murdered cushion, foreground left, stuffing spilling out
    polygon([(96, 900), (262, 864), (300, 952), (140, 990), (88, 952)], INK)
    polygon([(108, 902), (254, 872), (286, 946), (146, 978), (100, 948)], CUSHION)
    polygon([(196, 896), (252, 884), (262, 930), (206, 944)], (120, 74, 30))
    cloud(238, 908, 0.55, seed=51)
    cloud(150, 958, 0.45, seed=52)


def draw():
    room()
    sofa()
    dog()
    fluff_everywhere()


def encode_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    targets = []
    try:
        os.makedirs("/output", exist_ok=True)
        targets.append("/output/entry.png")
    except OSError:
        pass
    targets.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))
    for path in targets:
        try:
            size = encode_png(path)
            print(f"wrote {path} ({size} bytes)")
        except OSError as exc:
            print(f"skip {path}: {exc}")


if __name__ == "__main__":
    main()
