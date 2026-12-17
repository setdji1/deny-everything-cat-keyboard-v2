#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Pure Python standard library only (no Pillow/numpy, no system fonts).
Draws a bold cartoon at 2x supersample with hand-rolled primitives and a
built-in 5x7 bitmap font, box-downscales to 1024x1024, and writes a PNG
with a hand-rolled zlib/struct encoder to /output/entry.png.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
rows = [bytearray(W * 3) for _ in range(H)]


def _span(y, x0, x1, col):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    rows[y][x0 * 3:(x1 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * S), int(y1 * S)):
        _span(y, x0 * S, x1 * S - 1, col)


def rrect(x0, y0, x1, y1, r, col):
    rect(x0 + r, y0, x1 - r, y1, col)
    rect(x0, y0 + r, x1, y1 - r, col)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, col)


def ellipse(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(y, cx - dx, cx + dx, col)


def ring(cx, cy, rx, ry, thick, col, tilt=0.0):
    """Ellipse outline, optionally tilted (y offset proportional to x)."""
    steps = 220
    for i in range(steps):
        a = 2 * math.pi * i / steps
        x = cx + rx * math.cos(a)
        y = cy + ry * math.sin(a) + tilt * (x - cx)
        ellipse(x, y, thick, thick, col)


def poly(pts, col):
    pts = [(x * S, y * S) for x, y in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(y, xs[i], xs[i + 1], col)


def line(x0, y0, x1, y1, thick, col):
    """Thick line as a quad plus round caps."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * thick / 2, dx / L * thick / 2
    poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
          (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], col)
    ellipse(x0, y0, thick / 2, thick / 2, col)
    ellipse(x1, y1, thick / 2, thick / 2, col)


def arc(cx, cy, rx, ry, a0, a1, thick, col):
    steps = 60
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a),
                thick / 2, thick / 2, col)


# --- 5x7 bitmap font (rows top to bottom, '#' = pixel) -------------------
FONT = {
    'A': ".###./#...#/#...#/#####/#...#/#...#/#...#",
    'B': "####./#...#/#...#/####./#...#/#...#/####.",
    'C': ".####/#..../#..../#..../#..../#..../.####",
    'D': "###../#..#./#...#/#...#/#...#/#..#./###..",
    'E': "#####/#..../#..../####./#..../#..../#####",
    'F': "#####/#..../#..../####./#..../#..../#....",
    'G': ".####/#..../#..../#.###/#...#/#...#/.###.",
    'H': "#...#/#...#/#...#/#####/#...#/#...#/#...#",
    'I': ".###./..#../..#../..#../..#../..#../.###.",
    'J': "..###/...#./...#./...#./...#./#..#./.##..",
    'K': "#...#/#..#./#.#../##.../#.#../#..#./#...#",
    'L': "#..../#..../#..../#..../#..../#..../#####",
    'M': "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",
    'N': "#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",
    'O': ".###./#...#/#...#/#...#/#...#/#...#/.###.",
    'P': "####./#...#/#...#/####./#..../#..../#....",
    'Q': ".###./#...#/#...#/#...#/#.#.#/#..#./.##.#",
    'R': "####./#...#/#...#/####./#.#../#..#./#...#",
    'S': ".####/#..../#..../.###./....#/....#/####.",
    'T': "#####/..#../..#../..#../..#../..#../..#..",
    'U': "#...#/#...#/#...#/#...#/#...#/#...#/.###.",
    'V': "#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
    'W': "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",
    'X': "#...#/.#.#./..#../..#../..#../.#.#./#...#",
    'Y': "#...#/#...#/.#.#./..#../..#../..#../..#..",
    'Z': "#####/....#/...#./..#../.#.../#..../#####",
    ';': "...../..#../..#../...../..#../..#../.#...",
    ',': "...../...../...../...../..#../..#../.#...",
    ':': "...../..#../..#../...../..#../..#../.....",
    '?': ".###./#...#/....#/...#./..#../...../..#..",
    '!': "..#../..#../..#../..#../..#../...../..#..",
    '.': "...../...../...../...../...../...../..#..",
    "'": "..#../..#../.#.../...../...../...../.....",
    ' ': "...../...../...../...../...../...../.....",
}


def text(x, y, s, scale, col):
    """Draw text; scale = size of one font pixel in output pixels."""
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' ']).split('/')
        for gy, grow in enumerate(glyph):
            for gx, px in enumerate(grow):
                if px == '#':
                    rect(cx + gx * scale, y + gy * scale,
                         cx + (gx + 1) * scale, y + (gy + 1) * scale, col)
        cx += 6 * scale
    return cx - x


def text_w(s, scale):
    return len(s) * 6 * scale - scale


# --- palette ---------------------------------------------------------------
NAVY = (24, 28, 58); NAVY2 = (14, 16, 38)
BEZEL = (38, 42, 66); SCREEN = (8, 46, 44)
GREEN = (74, 255, 150); GREEN2 = (30, 200, 120)
RED = (235, 60, 70); WHITE = (255, 252, 245)
ORANGE = (245, 140, 40); ORANGE_D = (205, 100, 22)
CREAM = (255, 232, 196); PINK = (250, 150, 165)
INK = (30, 24, 34); GOLD = (255, 205, 55)
KEY = (226, 230, 240); KEY_D = (170, 178, 198); KBASE = (52, 56, 84)


def draw():
    # background: vertical gradient + glow behind monitor
    for y in range(1024):
        t = y / 1024
        col = tuple(int(NAVY[i] + (NAVY2[i] - NAVY[i]) * t) for i in range(3))
        rect(0, y, 1024, y + 1, col)
    ellipse(512, 320, 470, 300, (34, 70, 92))

    # ---- monitor with gibberish ----
    rrect(78, 52, 946, 566, 34, BEZEL)
    rrect(112, 86, 912, 516, 18, SCREEN)
    # window dots
    for i, c in enumerate((RED, GOLD, GREEN2)):
        ellipse(150 + i * 44, 122, 13, 13, c)
    text(760, 104, "MAIL", 5, (150, 230, 200))
    # gibberish lines, big and glowing
    text(146, 160, "ASDFGHJKL;;;;", 10, GREEN)
    text(146, 252, "QWERTYUIOP;;;", 10, GREEN)
    text(146, 344, "ZXCVBNM,,,,,,", 10, GREEN2)
    # monitor stand
    rect(462, 566, 562, 622, BEZEL)
    rrect(372, 614, 652, 644, 12, BEZEL)

    # ---- keyboard (big, bottom) ----
    poly([(36, 742), (988, 742), (1024, 1024), (0, 1024)], KBASE)
    key_rows = [(762, 812), (826, 876), (890, 940)]
    for ri, (ky0, ky1) in enumerate(key_rows):
        n = 12
        kw = 940 / n
        for ki in range(n):
            kx = 42 + ki * kw + (14 if ri == 1 else 0)
            rrect(kx, ky0, kx + kw - 12, ky1, 9, KEY)
            rrect(kx, ky1 - 12, kx + kw - 12, ky1, 6, KEY_D)
    rrect(300, 954, 724, 1006, 10, KEY)          # spacebar
    rrect(42, 954, 160, 1006, 10, KEY)
    rrect(864, 954, 982, 1006, 10, KEY)

    # ---- tail curling up on the right, striped ----
    arc(848, 762, 92, 132, -1.35, 1.55, 60, ORANGE)
    for a in (-0.9, -0.3, 0.3, 0.9):
        ellipse(848 + 92 * math.cos(a), 762 + 132 * math.sin(a),
                30, 22, ORANGE_D)
    ellipse(848 + 92 * math.cos(-1.35), 762 + 132 * math.sin(-1.35),
            32, 32, CREAM)                        # cream tail tip

    # ---- cat body sitting on the keyboard ----
    ellipse(512, 716, 268, 228, ORANGE)
    ellipse(512, 756, 168, 168, CREAM)            # belly
    for sx in (330, 694):                         # side stripes
        for sy in (640, 712, 784):
            ellipse(sx, sy, 44, 17, ORANGE_D)
    # hind paws peeking at the base
    ellipse(286, 930, 86, 44, ORANGE)
    ellipse(738, 930, 86, 44, ORANGE)
    for px in (286, 738):
        for off in (-34, 0, 34):
            line(px + off, 908, px + off, 940, 7, ORANGE_D)

    # ---- ears ----
    poly([(330, 392), (356, 196), (478, 300)], ORANGE)
    poly([(694, 392), (668, 196), (546, 300)], ORANGE)
    poly([(358, 356), (374, 248), (440, 310)], PINK)
    poly([(666, 356), (650, 248), (584, 310)], PINK)

    # ---- head ----
    ellipse(512, 452, 238, 202, ORANGE)
    ellipse(512, 528, 150, 104, CREAM)            # muzzle
    for sx, sy in ((452, 300), (512, 282), (572, 300)):   # forehead stripes
        line(sx, sy, sx, sy + 52, 20, ORANGE_D)
    ellipse(330, 500, 40, 26, (250, 170, 120))     # cheeks blush
    ellipse(694, 500, 40, 26, (250, 170, 120))

    # wide innocent eyes, pupils glancing sideways (away from the crime)
    for ex in (420, 604):
        ellipse(ex, 442, 62, 72, WHITE)
        ellipse(ex - 34, 424, 26, 34, INK)        # pupil up-left
        ellipse(ex - 44, 408, 10, 13, WHITE)      # sparkle
    # raised brows: pure innocence
    arc(420, 372, 58, 30, math.pi * 1.12, math.pi * 1.88, 15, ORANGE_D)
    arc(604, 372, 58, 30, math.pi * 1.12, math.pi * 1.88, 15, ORANGE_D)

    # nose + tiny whistling "who, me?" mouth, off to one side
    poly([(488, 512), (536, 512), (512, 540)], PINK)
    ellipse(468, 572, 21, 26, INK)
    ellipse(468, 572, 10, 14, (120, 60, 70))
    # whiskers
    for wy, tilt in ((520, -26), (548, 0), (576, 26)):
        line(392, wy, 252, wy + tilt, 7, WHITE)
        line(632, wy, 772, wy + tilt, 7, WHITE)

    # ---- raised paw: "stop, wasn't me!" ----
    line(348, 648, 238, 522, 92, ORANGE)
    ellipse(222, 496, 66, 76, ORANGE)
    ellipse(222, 514, 36, 42, PINK)               # main pad
    for tx, ty in ((172, 440), (222, 424), (272, 440)):
        ellipse(tx, ty, 17, 22, PINK)             # toe beans

    # ---- paw still planted on a glowing ENTER key ----
    rrect(632, 820, 900, 896, 12, RED)            # the pressed key glows
    text(806, 844, "ENTER", 3, WHITE)
    line(664, 640, 726, 824, 96, ORANGE)
    ellipse(730, 852, 74, 52, ORANGE)
    for off in (-40, -13, 14, 41):                # toes over the key
        ellipse(730 + off, 884, 19, 24, ORANGE)
        line(730 + off, 872, 730 + off, 896, 6, ORANGE_D)
    # motion / impact ticks around the pressed key
    for x0, y0, x1, y1 in ((916, 806, 954, 764), (924, 856, 968, 856)):
        line(x0, y0, x1, y1, 12, GOLD)

    # ---- crooked halo of innocence ----
    ring(512, 196, 128, 34, 15, GOLD, tilt=-0.16)
    for sx, sy in ((330, 150), (700, 128), (756, 220)):
        poly([(sx, sy - 26), (sx + 8, sy - 8), (sx + 26, sy), (sx + 8, sy + 8),
              (sx, sy + 26), (sx - 8, sy + 8), (sx - 26, sy),
              (sx - 8, sy - 8)], GOLD)

    # ---- speech bubble: the denial ----
    ellipse(196, 128, 168, 92, WHITE)
    poly([(300, 180), (368, 262), (238, 206)], WHITE)
    text(196 - text_w("ME?", 8) // 2, 62, "ME?", 8, INK)
    text(196 - text_w("NEVER", 7) // 2, 132, "NEVER", 7, INK)

    # pop-up notification overlapping the screen edge: the twist
    rrect(712, 378, 992, 478, 18, RED)
    text(742, 394, "SENT TO", 6, WHITE)
    text(742, 434, "BOSS!", 6, WHITE)


def downscale():
    out = []
    for y in range(1024):
        r0, r1 = rows[2 * y], rows[2 * y + 1]
        row = bytearray(1024 * 3)
        for x in range(1024):
            i, j = 6 * x, 3 * x
            row[j] = (r0[i] + r0[i + 3] + r1[i] + r1[i + 3]) // 4
            row[j + 1] = (r0[i + 1] + r0[i + 4] + r1[i + 1] + r1[i + 4]) // 4
            row[j + 2] = (r0[i + 2] + r0[i + 5] + r1[i + 2] + r1[i + 5]) // 4
        out.append(bytes(row))
    return out


def write_png(path, img_rows):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + r for r in img_rows)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    img = downscale()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png", img)
    print(f"wrote /output/entry.png 1024x1024 {size} bytes")


if __name__ == "__main__":
    main()
