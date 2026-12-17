import math
import os
import struct
import zlib

W = H = 512
SS = 2  # supersampling
CW, CH = W * SS, H * SS

canvas = [bytearray(b"\xfb\xf3\xe4" * CW) for _ in range(CH)]  # warm cream wall


def _blend(row, x, col):
    o = x * 3
    row[o] = col[0]
    row[o + 1] = col[1]
    row[o + 2] = col[2]


def ellipse(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    y0, y1 = max(0, int(cy - ry)), min(CH - 1, int(cy + ry))
    for y in range(y0, y1 + 1):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        x0, x1 = max(0, math.ceil(cx - dx)), min(CW - 1, int(cx + dx))
        row = canvas[y]
        for x in range(x0, x1 + 1):
            _blend(row, x, col)


def rect(x0, y0, x1, y1, col):
    x0, y0, x1, y1 = int(x0 * SS), int(y0 * SS), int(x1 * SS), int(y1 * SS)
    for y in range(max(0, y0), min(CH, y1)):
        row = canvas[y]
        for x in range(max(0, x0), min(CW, x1)):
            _blend(row, x, col)


def rrect(x0, y0, x1, y1, r, col):
    rect(x0 + r, y0, x1 - r, y1, col)
    rect(x0, y0 + r, x1, y1 - r, col)
    ellipse(x0 + r, y0 + r, r, r, col)
    ellipse(x1 - r, y0 + r, r, r, col)
    ellipse(x0 + r, y1 - r, r, r, col)
    ellipse(x1 - r, y1 - r, r, r, col)


def poly(pts, col):
    pts = [(x * SS, y * SS) for x, y in pts]
    ys = [p[1] for p in pts]
    y0, y1 = max(0, int(min(ys))), min(CH - 1, int(max(ys)))
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, y1_ = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1_ <= y < y2) or (y2 <= y < y1_):
                xs.append(x1 + (y - y1_) * (x2 - x1) / (y2 - y1_))
        xs.sort()
        row = canvas[y]
        for i in range(0, len(xs) - 1, 2):
            a, b = max(0, math.ceil(xs[i])), min(CW - 1, int(xs[i + 1]))
            for x in range(a, b + 1):
                _blend(row, x, col)


def arc(cx, cy, rx, ry, a0, a1, thick, col, steps=40):
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a), thick, thick, col)


# ---------- room ----------
rect(0, 400, W, H, (234, 216, 192))  # floor
rect(0, 398, W, 404, (214, 192, 162))  # baseboard

# ---------- sofa ----------
SOFA = (46, 104, 96)  # deep teal
DARK = (33, 78, 72)
LIGHT = (64, 128, 118)
rrect(52, 322, 460, 432, 26, SOFA)  # seat base
rrect(56, 250, 456, 360, 24, SOFA)  # backrest
rrect(30, 300, 112, 435, 26, LIGHT)  # left arm
rrect(400, 300, 482, 435, 26, LIGHT)  # right arm
rect(60, 420, 452, 436, DARK)  # shadow under seat

# exploded cushion: burst seam (dark opening + jagged flaps)
poly(
    [
        (140, 268),
        (172, 240),
        (196, 266),
        (222, 236),
        (250, 264),
        (278, 234),
        (304, 262),
        (330, 238),
        (356, 266),
        (380, 246),
        (396, 272),
        (370, 292),
        (330, 282),
        (300, 296),
        (268, 280),
        (240, 298),
        (208, 282),
        (180, 296),
        (152, 282),
    ],
    (43, 37, 33),
)
# torn cushion behind the dog
rrect(120, 240, 392, 330, 18, (208, 96, 66))
poly([(150, 250), (196, 226), (222, 252), (258, 220), (290, 250), (322, 224),
      (352, 250), (378, 232), (368, 268), (330, 262), (300, 280), (266, 262),
      (232, 282), (200, 262), (170, 276)], (43, 37, 33))
poly([(150, 250), (140, 220), (178, 240)], (232, 120, 88))
poly([(378, 232), (394, 206), (360, 226)], (232, 120, 88))

# ---------- fluff ----------
FL = (255, 255, 255)
SH = (232, 226, 216)
fluffs = [
    (120, 250, 30),
    (150, 210, 26),
    (188, 196, 34),
    (228, 178, 30),
    (268, 168, 36),
    (308, 176, 30),
    (346, 192, 34),
    (382, 210, 28),
    (412, 244, 26),
    (100, 282, 24),
    (428, 280, 24),
    (170, 240, 22),
    (230, 222, 24),
    (290, 214, 26),
    (340, 226, 22),
    (390, 244, 20),
    (206, 162, 16),
    (318, 158, 18),
    (258, 150, 20),
    (140, 186, 14),
    (368, 170, 16),
    (90, 320, 16),
    (438, 316, 14),
    (70, 360, 12),
    (448, 356, 12),
    (110, 402, 18),
    (170, 430, 16),
    (300, 438, 18),
    (370, 424, 14),
    (416, 396, 12),
    (60, 428, 10),
    (452, 424, 10),
]
for cx, cy, r in fluffs:
    ellipse(cx + 2, cy + 3, r + 2, r * 0.9 + 2, (214, 204, 190))
for cx, cy, r in fluffs:
    ellipse(cx, cy, r, r * 0.9, FL)
# stray tufts
for cx, cy, r in [
    (88, 200, 6),
    (430, 190, 7),
    (60, 260, 5),
    (460, 250, 6),
    (210, 120, 5),
    (300, 110, 6),
    (140, 140, 4),
    (360, 132, 5),
]:
    ellipse(cx, cy, r, r, FL)

# ---------- dog ----------
GOLD = (232, 169, 79)
GOLD_D = (203, 138, 52)
CREAM = (247, 222, 180)
INK = (43, 33, 25)

ellipse(256, 352, 74, 52, GOLD)  # body
ellipse(256, 356, 46, 38, CREAM)  # chest
ellipse(222, 388, 22, 14, CREAM)  # left paw
ellipse(290, 388, 22, 14, CREAM)  # right paw
ellipse(206, 292, 22, 40, GOLD_D)  # left ear
ellipse(306, 292, 22, 40, GOLD_D)  # right ear
ellipse(256, 272, 54, 50, GOLD)  # head
ellipse(256, 296, 30, 20, CREAM)  # muzzle
ellipse(256, 285, 10, 7, INK)  # nose
# serene closed eyes (denial bliss)
arc(234, 262, 14, 8, math.pi * 0.15, math.pi * 0.85, 3.2, INK, steps=18)
arc(278, 262, 14, 8, math.pi * 0.15, math.pi * 0.85, 3.2, INK, steps=18)
# raised brows
arc(234, 240, 16, 6, math.pi * 1.1, math.pi * 1.9, 2.6, INK, steps=14)
arc(278, 240, 16, 6, math.pi * 1.1, math.pi * 1.9, 2.6, INK, steps=14)
# little smile with a tongue out: serene denial
arc(256, 300, 10, 6, math.pi * 0.2, math.pi * 0.8, 2.4, INK, steps=12)
ellipse(256, 306, 6, 5, (232, 130, 140))
# fluff on the dog's head
ellipse(256, 224, 14, 12, FL)

# ---------- downsample + png ----------
rows = []
for y in range(H):
    row = bytearray(W * 3)
    for x in range(W):
        r = g = b = 0
        for dy in range(SS):
            sub = canvas[y * SS + dy]
            for dx in range(SS):
                o = (x * SS + dx) * 3
                r += sub[o]
                g += sub[o + 1]
                b += sub[o + 2]
        k = SS * SS
        o = x * 3
        row[o] = r // k
        row[o + 1] = g // k
        row[o + 2] = b // k
    rows.append(row)

raw = b"".join(b"\x00" + bytes(r) for r in rows)


def chunk(t, d):
    return (
        struct.pack(">I", len(d))
        + t
        + d
        + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    )


png = (
    b"\x89PNG\r\n\x1a\n"
    + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    + chunk(b"IDAT", zlib.compress(raw, 9))
    + chunk(b"IEND", b"")
)

out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "entry.png"), "wb") as f:
    f.write(png)
