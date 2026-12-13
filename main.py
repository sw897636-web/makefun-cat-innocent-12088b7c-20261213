#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A flat-shape scene drawn with the standard library only: a serene orange
cat sits primly under a slightly crooked halo, gazing away, while its
other paw is still inside the tipped-over treat bag and the spilled
kibble has been restacked into a suspiciously neat pyramid.

Rendered at 2x and box-downsampled for clean edges, then encoded as a
PNG by hand (zlib + struct). Deterministic, no network, no assets.
"""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2
S = W * SS
canvas = bytearray(S * S * 3)


def _span(y, x0, x1, col):
    if y < 0 or y >= S:
        return
    x0 = max(0, x0)
    x1 = min(S - 1, x1)
    if x1 < x0:
        return
    i = (y * S + x0) * 3
    canvas[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x, y, w, h, col):
    for yy in range(int(y * SS), int((y + h) * SS)):
        _span(yy, int(x * SS), int((x + w) * SS) - 1, col)


def ellipse(cx, cy, rx, ry, col, rot=0.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry) + 2
    for yy in range(int(cy - ext), int(cy + ext) + 1):
        dy = yy - cy
        # Solve the rotated-ellipse quadratic for this scanline.
        a = (cr / rx) ** 2 + (sr / ry) ** 2
        b = 2 * dy * cr * sr * (1 / rx ** 2 - 1 / ry ** 2)
        c = dy * dy * ((sr / rx) ** 2 + (cr / ry) ** 2) - 1
        disc = b * b - 4 * a * c
        if disc < 0:
            continue
        root = math.sqrt(disc)
        _span(yy, int(cx + (-b - root) / (2 * a)),
              int(cx + (-b + root) / (2 * a)), col)


def poly(points, col):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(yy, int(nodes[i]), int(nodes[i + 1]), col)


def capsule(x1, y1, x2, y2, r, col):
    x1, y1, x2, y2, r = x1 * SS, y1 * SS, x2 * SS, y2 * SS, r * SS
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1.0
    for yy in range(int(min(y1, y2) - r), int(max(y1, y2) + r) + 1):
        if yy < 0 or yy >= S:
            continue
        run = None
        for xx in range(int(min(x1, x2) - r), int(max(x1, x2) + r) + 1):
            t = max(0.0, min(1.0, ((xx - x1) * dx + (yy - y1) * dy) / length2))
            near = (xx - x1 - t * dx) ** 2 + (yy - y1 - t * dy) ** 2 <= r * r
            if near and run is None:
                run = xx
            elif not near and run is not None:
                _span(yy, run, xx - 1, col)
                run = None
        if run is not None:
            _span(yy, run, int(max(x1, x2) + r), col)


def ring(cx, cy, rx, ry, thick, col, rot=0.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry) + thick * SS
    inner = 1.0 - thick * SS / min(rx, ry)
    for yy in range(int(cy - ext), int(cy + ext) + 1):
        if yy < 0 or yy >= S:
            continue
        run = None
        for xx in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = xx - cx, yy - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            d = u * u + v * v
            near = inner * inner <= d <= 1.0
            if near and run is None:
                run = xx
            elif not near and run is not None:
                _span(yy, run, xx - 1, col)
                run = None
        if run is not None:
            _span(yy, run, int(cx + ext), col)


def arc(cx, cy, rx, ry, start, end, r, col):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = start + (end - start) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], r, col)
        prev = p


# Palette
WALL = (246, 231, 200)
WALL_D = (238, 214, 170)
FLOOR = (42, 140, 132)
FLOOR_D = (34, 116, 110)
RUG = (238, 108, 82)
RUG_D = (214, 84, 62)
CAT = (244, 141, 52)
CAT_D = (214, 104, 34)
CREAM = (255, 243, 219)
INK = (43, 36, 48)
PINK = (244, 143, 152)
BAG = (205, 44, 58)
BAG_D = (160, 30, 46)
BAG_L = (232, 84, 92)
GOLD = (250, 196, 64)
KIBBLE = (146, 92, 44)
KIBBLE_D = (112, 66, 30)
KIBBLE_L = (184, 126, 64)
WHITE = (255, 255, 255)


def kibble(cx, cy, r, col=KIBBLE):
    ellipse(cx, cy + r * 0.18, r, r * 0.82, KIBBLE_D)
    ellipse(cx, cy, r, r * 0.82, col)
    ellipse(cx - r * 0.32, cy - r * 0.3, r * 0.34, r * 0.2, KIBBLE_L)


def draw():
    # Room: warm wall, teal floor, coral rug.
    rect(0, 0, W, H, WALL)
    for x in range(-200, 1200, 170):
        poly([(x, 0), (x + 70, 0), (x + 70, 700), (x, 700)], WALL_D)
    rect(0, 690, W, 334, FLOOR)
    rect(0, 690, W, 14, FLOOR_D)
    ellipse(512, 880, 470, 128, RUG)
    ellipse(512, 880, 410, 104, RUG_D)
    ellipse(512, 880, 352, 84, RUG)

    # Soft shadows.
    ellipse(330, 905, 235, 42, (196, 70, 52))
    ellipse(800, 815, 190, 36, (196, 70, 52))

    # Tail curling out on the left, tip primly striped.
    arc(215, 790, 120, 95, math.radians(95), math.radians(330), 34, CAT)
    arc(215, 790, 120, 95, math.radians(300), math.radians(330), 34, CAT_D)
    arc(215, 790, 120, 95, math.radians(262), math.radians(282), 34, CAT_D)

    # Body: a composed pear, cream belly.
    ellipse(340, 640, 205, 265, CAT)
    ellipse(340, 700, 128, 185, CREAM)
    for i, yy in enumerate((520, 585, 650)):
        arc(205, yy, 55, 26, math.radians(200), math.radians(320), 13, CAT_D)
        arc(475, yy, 55, 26, math.radians(220), math.radians(340), 13, CAT_D)

    # The guilty arm: stretched long toward the bag, before the bag
    # is drawn over its end so the paw vanishes inside the opening.
    capsule(470, 640, 748, 600, 42, CAT)
    capsule(548, 592, 566, 662, 11, CAT_D)
    capsule(628, 582, 644, 650, 11, CAT_D)

    # Prim front leg and paw, planted neatly in front.
    capsule(300, 760, 300, 885, 46, CAT)
    ellipse(300, 900, 62, 34, CAT)
    for dx in (-30, 0, 30):
        capsule(300 + dx, 884, 300 + dx, 906, 5, CAT_D)
    ellipse(455, 905, 66, 34, CAT)
    for dx in (-30, 0, 30):
        capsule(455 + dx, 889, 455 + dx, 911, 5, CAT_D)

    # Ears, then head.
    poly([(215, 300), (245, 130), (345, 225)], CAT)
    poly([(465, 300), (435, 130), (335, 225)], CAT)
    poly([(245, 275), (262, 180), (322, 232)], PINK)
    poly([(435, 275), (418, 180), (358, 232)], PINK)
    ellipse(340, 360, 185, 168, CAT)
    for dx in (-52, 0, 52):
        capsule(340 + dx, 205, 340 + dx, 252, 13, CAT_D)
    ellipse(340, 445, 105, 74, CREAM)

    # Face: huge eyes gazing up and away, raised brows, tiny mouth.
    for ex in (272, 408):
        ellipse(ex, 352, 44, 52, WHITE)
        ellipse(ex - 16, 330, 21, 27, INK)
        ellipse(ex - 23, 318, 8, 10, WHITE)
        arc(ex, 300, 46, 30, math.radians(200), math.radians(330), 8, CAT_D)
    poly([(322, 428), (358, 428), (340, 448)], PINK)
    arc(322, 448, 19, 15, math.radians(15), math.radians(165), 6, INK)
    arc(358, 448, 19, 15, math.radians(15), math.radians(165), 6, INK)
    ellipse(228, 440, 34, 20, (248, 178, 140))
    ellipse(452, 440, 34, 20, (248, 178, 140))
    for side in (-1, 1):
        for i, dy in enumerate((-16, 4, 24)):
            capsule(340 + side * 78, 438 + dy,
                    340 + side * 205, 424 + dy + i * 12, 5, (120, 96, 80))

    # Crooked halo: innocence, slightly askew.
    ring(340, 118, 118, 34, 15, GOLD, rot=math.radians(-9))
    ring(340, 118, 118, 34, 6, (255, 226, 140), rot=math.radians(-9))
    # One nervous sweat drop gives the calm act away.
    poly([(528, 238), (556, 292), (500, 292)], (110, 190, 230))
    ellipse(528, 292, 28, 26, (110, 190, 230))
    ellipse(518, 286, 9, 12, (205, 238, 252))

    # Tipped treat bag on the right, mouth toward the cat. The paw
    # drawn earlier disappears under the bag's dark opening.
    poly([(735, 500), (955, 455), (985, 735), (765, 790)], BAG)
    poly([(735, 500), (955, 455), (965, 540), (748, 590)], BAG_L)
    poly([(955, 455), (985, 735), (940, 742), (918, 468)], BAG_D)
    for i in range(5):
        yy = 470 + i * 56
        capsule(948, yy, 972, yy + 22, 7, BAG_D)
    # Cream label with a fish.
    poly([(800, 565), (915, 545), (928, 665), (812, 690)], CREAM)
    ellipse(858, 618, 38, 21, FLOOR)
    poly([(892, 618), (920, 596), (920, 640)], FLOOR)
    ellipse(838, 612, 6, 6, WHITE)
    # Torn dark opening swallowing the paw.
    ellipse(748, 612, 58, 92, (58, 24, 30), rot=math.radians(12))
    ellipse(748, 612, 40, 72, (34, 14, 20), rot=math.radians(12))
    poly([(706, 528), (750, 556), (718, 580)], BAG_D)
    poly([(708, 698), (752, 668), (724, 642)], BAG_D)
    # The paw itself, still inside the bag: caught in the act.
    ellipse(726, 600, 30, 52, CAT)
    ellipse(720, 604, 13, 18, PINK)
    for ty in (562, 588, 614, 640):
        ellipse(706, ty, 10, 9, PINK)

    # The peace offering: spilled kibble restacked into a perfect
    # pyramid, each piece placed with suspicious care.
    base_y, rows = 918, 6
    for row in range(rows):
        count = rows - row
        y = base_y - row * 44
        for i in range(count):
            x = 628 + (i - (count - 1) / 2) * 62
            kibble(x, y, 31)
    # A tiny white flag planted on top, as if this settles it.
    capsule(628, 672, 628, 592, 6, INK)
    poly([(628, 592), (700, 612), (628, 636)], WHITE)
    ellipse(628, 590, 9, 9, GOLD)
    # Sparkles of pride around the pyramid.
    for sx, sy, sr in ((500, 700, 20), (758, 712, 16), (688, 612, 14)):
        poly([(sx, sy - sr), (sx + sr * 0.28, sy - sr * 0.28),
              (sx + sr, sy), (sx + sr * 0.28, sy + sr * 0.28),
              (sx, sy + sr), (sx - sr * 0.28, sy + sr * 0.28),
              (sx - sr, sy), (sx - sr * 0.28, sy - sr * 0.28)], GOLD)

    # A few escapees that did not make the pyramid.
    for x, y in ((520, 945), (745, 952), (815, 905), (478, 905), (700, 968)):
        kibble(x, y, 17)


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        top = (y * 2) * S * 3
        bot = top + S * 3
        for x in range(W):
            i = top + x * 6
            j = bot + x * 6
            raw.append((canvas[i] + canvas[i + 3] +
                        canvas[j] + canvas[j + 3]) // 4)
            raw.append((canvas[i + 1] + canvas[i + 4] +
                        canvas[j + 1] + canvas[j + 4]) // 4)
            raw.append((canvas[i + 2] + canvas[i + 5] +
                        canvas[j + 2] + canvas[j + 5]) // 4)

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(encode_png())


if __name__ == "__main__":
    main()
