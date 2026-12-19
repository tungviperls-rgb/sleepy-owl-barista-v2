"""Brewed to Perfection v3: the sleepy owl barista, upside down.

Pure-stdlib scene (no PIL, no assets, no network, deterministic).
Drawn on a 2048x2048 canvas, downsampled to a 1024x1024 entry.png.

The gag, readable at thumbnail size: it is 5am on his FIRST DAY, and
the young owl barista has fallen asleep the owl way -- hanging upside
down from his perch above the counter, eyes shut, Zzz drifting up --
while one wing still pours steamed milk into the oversized cup below
his head. His first latte art is not a heart: it is a crescent moon
and stars, the night sky he would rather be sleeping under.
"""

import math
import os
import struct
import zlib

W = H = 2048

# ---------------------------------------------------------------- palette
WALL_TOP = (40, 34, 78)
WALL_BOT = (116, 64, 76)
WOOD_DARK = (92, 56, 34)
WOOD = (142, 92, 52)
WOOD_LIGHT = (182, 128, 76)
CREAM = (250, 238, 214)
PAPER = (255, 248, 230)
OWL = (156, 104, 62)
OWL_DARK = (108, 70, 40)
OWL_DEEP = (76, 48, 28)
BELLY = (243, 222, 182)
FACE = (252, 236, 202)
INK = (43, 30, 22)
APRON = (186, 64, 54)
APRON_DARK = (144, 46, 42)
TEAL = (36, 128, 130)
TEAL_DARK = (24, 92, 98)
GOLD = (236, 180, 84)
ORANGE = (240, 146, 52)
COFFEE = (96, 56, 30)
COFFEE_DARK = (68, 40, 22)
FOAM = (253, 242, 216)
METAL = (186, 196, 202)
METAL_DARK = (112, 124, 132)
BOARD = (44, 60, 56)
CHALK = (240, 244, 234)
DAWN_TOP = (255, 188, 116)
DAWN_BOT = (255, 234, 190)
MOON = (255, 246, 200)
BLUSH = (240, 152, 128)
SLEEP_BLUE = (178, 218, 242)
LEAF = (72, 140, 92)
LEAF_DARK = (48, 106, 70)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def _span(self, y, x0, x1, color, alpha=255):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        n = x1 - x0 + 1
        if alpha >= 255:
            self.px[i:i + n * 3] = bytes(color) * n
        else:
            a = alpha / 255.0
            r, g, b = color
            for k in range(i, i + n * 3, 3):
                self.px[k] = int(self.px[k] * (1 - a) + r * a)
                self.px[k + 1] = int(self.px[k + 1] * (1 - a) + g * a)
                self.px[k + 2] = int(self.px[k + 2] * (1 - a) + b * a)

    def rect(self, x0, y0, x1, y1, color, alpha=255):
        for y in range(int(y0), int(y1) + 1):
            self._span(y, int(x0), int(x1), color, alpha)

    def gradient(self, x0, y0, x1, y1, top, bot):
        span = max(1, y1 - y0)
        for y in range(int(y0), int(y1) + 1):
            t = (y - y0) / span
            c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
            self._span(y, int(x0), int(x1), c)

    def ellipse(self, cx, cy, rx, ry, color, alpha=255):
        cx, cy, rx, ry = int(cx), int(cy), int(rx), int(ry)
        for y in range(cy - ry, cy + ry + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = int(rx * math.sqrt(1 - t * t))
            self._span(y, cx - dx, cx + dx, color, alpha)

    def ring(self, cx, cy, rx, ry, thick, color, alpha=255):
        self.ellipse(cx, cy, rx, ry, color, alpha)
        # caller redraws the middle; kept simple on purpose

    def rot_ellipse(self, cx, cy, rx, ry, deg, color, alpha=255):
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)
        ext = int(math.hypot(rx, ry)) + 2
        for y in range(int(cy) - ext, int(cy) + ext + 1):
            if y < 0 or y >= self.h:
                continue
            run = None
            for x in range(int(cx) - ext, int(cx) + ext + 1):
                dx, dy = x - cx, y - cy
                u = (dx * ca + dy * sa) / rx
                v = (-dx * sa + dy * ca) / ry
                inside = u * u + v * v <= 1.0
                if inside and run is None:
                    run = x
                elif not inside and run is not None:
                    self._span(y, run, x - 1, color, alpha)
                    run = None
            if run is not None:
                self._span(y, run, int(cx) + ext, color, alpha)

    def polygon(self, pts, color, alpha=255):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._span(y, int(xs[i]), int(xs[i + 1]), color, alpha)

    def line(self, x1, y1, x2, y2, thick, color, alpha=255):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 4))
        r = max(1, thick // 2)
        for i in range(steps + 1):
            t = i / steps
            self.ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                         r, r, color, alpha)

    def arc(self, cx, cy, rx, ry, a0, a1, thick, color, alpha=255):
        steps = max(8, int(abs(a1 - a0) * max(rx, ry) / 6))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            self.ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a),
                         thick // 2, thick // 2, color, alpha)

    def rrect(self, x0, y0, x1, y1, rad, color, alpha=255):
        self.rect(x0 + rad, y0, x1 - rad, y1, color, alpha)
        self.rect(x0, y0 + rad, x1, y1 - rad, color, alpha)
        for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad),
                       (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
            self.ellipse(cx, cy, rad, rad, color, alpha)


# ---------------------------------------------------------------- 5x7 font
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def text(cv, s, cx, cy, scale, color):
    w = len(s) * 6 * scale - scale
    x = int(cx - w / 2)
    y = int(cy - 7 * scale / 2)
    for ch in s.upper():
        rows = FONT.get(ch, FONT[" "]).split()
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == "1":
                    cv.rect(x + c * scale, y + r * scale,
                            x + (c + 1) * scale - 1, y + (r + 1) * scale - 1,
                            color)
        x += 6 * scale


def star(cv, cx, cy, r, color):
    cv.polygon([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28),
                (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
                (cx, cy + r), (cx - r * 0.28, cy + r * 0.28),
                (cx - r, cy), (cx - r * 0.28, cy - r * 0.28)], color)


def bean(cv, cx, cy, deg):
    cv.rot_ellipse(cx, cy, 34, 24, deg, COFFEE_DARK)
    a = math.radians(deg)
    cv.line(cx - 26 * math.cos(a), cy - 26 * math.sin(a),
            cx + 26 * math.cos(a), cy + 26 * math.sin(a), 7, COFFEE)


# ---------------------------------------------------------------- scene
def draw(cv):
    # wall + floor glow
    cv.gradient(0, 0, W - 1, H - 1, WALL_TOP, WALL_BOT)
    for i in range(9):  # soft dawn glow behind the owl
        cv.ellipse(1024, 980, 900 - i * 70, 820 - i * 64,
                   (255, 190, 120), alpha=10)

    # arched dawn window, left
    cv.rrect(96, 150, 560, 940, 220, WOOD_DARK)
    cv.rrect(128, 182, 528, 908, 196, DAWN_BOT)
    cv.gradient(128, 182, 528, 908, (168, 150, 205), DAWN_TOP)
    cv.ellipse(430, 330, 74, 74, MOON)               # fading moon
    cv.ellipse(468, 308, 66, 66, (190, 160, 198))
    cv.ellipse(300, 760, 250, 120, (255, 170, 110))  # rising sun
    cv.ellipse(300, 760, 170, 84, (255, 205, 140))
    for sx, sy in ((210, 300), (300, 240), (250, 430), (460, 520)):
        star(cv, sx, sy, 18, PAPER)
    cv.rect(312, 182, 344, 908, WOOD_DARK)
    cv.rect(128, 540, 528, 572, WOOD_DARK)
    cv.rect(76, 928, 580, 972, WOOD)
    # plant on the sill
    cv.polygon([(180, 928), (300, 928), (282, 850), (198, 850)], TEAL)
    for dx, dy, deg in ((-40, -70, -35), (0, -95, 0), (42, -70, 35)):
        cv.rot_ellipse(240 + dx, 850 + dy, 26, 62, deg, LEAF)

    # shelves with jars and mugs, right
    for sy in (300, 560):
        cv.rect(1520, sy, 1980, sy + 30, WOOD)
        cv.rect(1520, sy + 30, 1980, sy + 44, WOOD_DARK)
    for i, (jx, jc) in enumerate(((1580, GOLD), (1700, TEAL), (1820, APRON))):
        cv.rrect(jx, 176, jx + 92, 300, 16, jc)
        cv.rect(jx + 8, 158, jx + 84, 182, WOOD_DARK)
        cv.ellipse(jx + 46, 238, 26, 30, PAPER, alpha=200)
    for i, mc in enumerate((CREAM, TEAL, GOLD, APRON)):
        mx = 1560 + i * 112
        cv.rrect(mx, 462, mx + 78, 560, 12, mc)
        cv.arc(mx + 92, 512, 26, 34, -1.3, 1.3, 14, mc)

    # chalk menu board, right
    cv.rrect(1500, 700, 1990, 1160, 24, WOOD_DARK)
    cv.rrect(1532, 732, 1958, 1128, 16, BOARD)
    text(cv, "MENU", 1745, 800, 11, CHALK)
    cv.line(1600, 856, 1890, 856, 6, CHALK)
    text(cv, "LATTE", 1745, 930, 9, CHALK)
    text(cv, "MOON", 1745, 1030, 9, GOLD)
    star(cv, 1608, 1030, 22, GOLD)
    star(cv, 1882, 1030, 22, GOLD)

    # string lights across the top
    for i in range(13):
        t = i / 12
        x = 60 + t * 1930
        y = 66 + 120 * math.sin(t * math.pi)
        if i:
            pt = (i - 1) / 12
            cv.line(60 + pt * 1930, 66 + 120 * math.sin(pt * math.pi),
                    x, y, 6, INK)
        cv.ellipse(x, y + 34, 30, 38, (255, 214, 130), alpha=70)
        cv.ellipse(x, y + 30, 17, 23, (255, 224, 150))

    # perch branch across the cafe
    cv.line(120, 392, 1960, 318, 54, WOOD_DARK)
    cv.line(120, 378, 1960, 304, 20, WOOD)
    cv.line(420, 372, 300, 268, 26, WOOD_DARK)
    cv.line(1660, 330, 1790, 232, 24, WOOD_DARK)
    for lx, ly, deg in ((270, 240, -40), (330, 220, 15), (1820, 205, 40),
                        (1760, 190, -15), (150, 350, -60)):
        cv.rot_ellipse(lx, ly, 30, 70, deg, LEAF)
        cv.rot_ellipse(lx, ly, 16, 48, deg, LEAF_DARK)

    # his cap, hung on the branch while he sleeps
    cv.ellipse(430, 452, 120, 74, TEAL)
    cv.rect(310, 440, 550, 478, TEAL_DARK)
    cv.ellipse(560, 486, 96, 26, TEAL_DARK)
    cv.ellipse(430, 392, 26, 20, GOLD)

    # ---------------- the owl, hanging upside down ----------------
    # legs + gripping toes
    for fx in (884, 1164):
        cv.line(fx, 470, fx, 352, 44, OWL_DARK)
        for toe in (-52, 0, 52):
            cv.arc(fx + toe, 352, 34, 40, math.pi * 0.95, math.pi * 2.05,
                   26, ORANGE)
    # limp left wing (behind body)
    cv.rot_ellipse(588, 920, 138, 380, 14, OWL_DARK)
    cv.rot_ellipse(588, 920, 96, 320, 14, OWL)
    for i in range(4):
        cv.line(540 + i * 34, 1080, 520 + i * 34, 1240, 12, OWL_DEEP)
    # body
    cv.rot_ellipse(1024, 800, 438, 512, -4, OWL_DARK)
    cv.rot_ellipse(1024, 792, 414, 488, -4, OWL)
    for i in range(26):  # feather scallops on the shoulders
        a = math.radians(200 + i * 5.6)
        cv.arc(1024 + 372 * math.cos(a), 800 + 448 * math.sin(a),
               34, 26, 0.15, math.pi - 0.15, 9, OWL_DARK)
    # belly + apron (hanging toward his head, as aprons do upside down)
    cv.ellipse(1024, 800, 302, 392, BELLY)
    cv.polygon([(796, 540), (1252, 540), (1352, 1096), (696, 1096)], APRON)
    cv.polygon([(796, 540), (1252, 540), (1284, 760), (764, 760)], APRON_DARK)
    cv.line(796, 540, 696, 1096, 14, APRON_DARK)
    cv.line(1252, 540, 1352, 1096, 14, APRON_DARK)
    cv.rrect(920, 940, 1128, 1064, 20, APRON_DARK)      # pocket
    cv.line(920, 972, 1128, 972, 10, GOLD)
    bean(cv, 1024, 1018, 30)
    # FIRST DAY name tag, pinned upright so customers can read it
    cv.rrect(786, 616, 1262, 836, 26, PAPER)
    cv.ellipse(1024, 644, 16, 16, GOLD)
    text(cv, "FIRST", 1024, 706, 11, INK)
    text(cv, "DAY", 1024, 792, 11, APRON)

    # head (at the bottom -- he is upside down)
    cv.ellipse(1024, 1172, 356, 336, OWL_DARK)
    cv.ellipse(1024, 1164, 334, 314, OWL)
    # ear tufts pointing down
    cv.polygon([(742, 1330), (588, 1568), (858, 1446)], OWL_DARK)
    cv.polygon([(1306, 1330), (1460, 1568), (1190, 1446)], OWL_DARK)
    cv.polygon([(756, 1352), (648, 1518), (842, 1432)], OWL)
    cv.polygon([(1292, 1352), (1400, 1518), (1206, 1432)], OWL)
    # face disc
    cv.ellipse(1024, 1172, 288, 262, FACE)
    cv.ellipse(880, 1086, 128, 118, PAPER, alpha=160)
    cv.ellipse(1168, 1086, 128, 118, PAPER, alpha=160)
    # beak ABOVE the eyes: the upside-down tell
    cv.polygon([(1024, 1006), (1092, 1140), (956, 1140)], ORANGE)
    cv.polygon([(1024, 1006), (1062, 1104), (986, 1104)], GOLD)
    # shut, contented eyes with heavy bags
    for ex in (876, 1172):
        cv.arc(ex, 1232, 92, 62, math.pi * 0.08, math.pi * 0.92, 30, INK)
        cv.arc(ex, 1286, 78, 44, math.pi * 0.15, math.pi * 0.85, 12,
               (196, 150, 116))
        for lx in (-64, 0, 64):
            cv.line(ex + lx, 1288, ex + lx * 1.15, 1324, 11, INK)
    # blush + tiny sleeping smile under the eyes
    cv.ellipse(796, 1306, 62, 36, BLUSH, alpha=190)
    cv.ellipse(1252, 1306, 62, 36, BLUSH, alpha=190)
    cv.arc(1024, 1336, 44, 30, math.pi * 1.12, math.pi * 1.88, 14, OWL_DEEP)
    # Zzz drifting up past his head
    text(cv, "Z", 1436, 1010, 9, SLEEP_BLUE)
    text(cv, "Z", 1524, 900, 13, SLEEP_BLUE)
    text(cv, "Z", 1636, 760, 18, SLEEP_BLUE)

    # right wing reaching down to the pitcher, still pouring asleep
    cv.rot_ellipse(1418, 1046, 142, 392, -46, OWL_DARK)
    cv.rot_ellipse(1418, 1046, 104, 340, -46, OWL)
    for i in range(4):
        cv.line(1560 + i * 30, 1246 - i * 18, 1636 + i * 26, 1336 - i * 14,
                12, OWL_DEEP)

    # counter
    cv.rect(0, 1612, W - 1, H - 1, WOOD_FRONT if False else (112, 70, 42))
    cv.rect(0, 1612, W - 1, 1684, WOOD_LIGHT)
    cv.rect(0, 1684, W - 1, 1700, WOOD_DARK)
    for i in range(7):
        cv.line(60 + i * 300, 1760, 240 + i * 300, 1760, 10, WOOD_DARK)
        cv.line(120 + i * 300, 1900, 300 + i * 300, 1900, 10, WOOD_DARK)

    # ringing alarm clock, 5am, left on the counter
    for bx in (216, 404):
        cv.ellipse(bx, 1408, 62, 44, GOLD)
        cv.line(310, 1460, bx, 1428, 16, METAL_DARK)
    cv.ellipse(310, 1532, 142, 142, APRON)
    cv.ellipse(310, 1532, 118, 118, PAPER)
    for i in range(12):
        a = i * math.pi / 6
        cv.ellipse(310 + 96 * math.cos(a), 1532 + 96 * math.sin(a),
                   9, 9, INK)
    cv.line(310, 1532, 310, 1446, 18, INK)                    # minute: 12
    cv.line(310, 1532, 376, 1572, 22, INK)                    # hour: 5
    cv.ellipse(310, 1532, 18, 18, APRON)
    cv.line(238, 1652, 204, 1712, 20, METAL_DARK)
    cv.line(382, 1652, 416, 1712, 20, METAL_DARK)
    for r in (176, 214):
        cv.arc(310, 1532, r, r, math.pi * 1.18, math.pi * 1.52, 13, GOLD)
        cv.arc(310, 1532, r, r, math.pi * 1.48, math.pi * 1.82, 13, GOLD)

    # croissant on a plate, right
    cv.ellipse(1746, 1696, 216, 52, PAPER)
    cv.ellipse(1746, 1686, 176, 40, CREAM)
    for i, (dx, rx) in enumerate(((-128, 62), (-64, 84), (0, 96),
                                  (64, 84), (128, 62))):
        cv.ellipse(1746 + dx, 1648 - (26 if i in (1, 3) else 0) -
                   (40 if i == 2 else 0), rx, 58, (214, 150, 78))
        cv.arc(1746 + dx, 1648, rx - 18, 40, math.pi * 1.1, math.pi * 1.9,
               10, (172, 108, 50))

    # ---------------- the oversized cup + moon latte art ----------------
    cv.ellipse(1024, 1948, 640, 96, INK, alpha=70)           # shadow
    cv.ellipse(1024, 1928, 612, 104, PAPER)                  # saucer
    cv.ellipse(1024, 1916, 500, 82, CREAM)
    cv.arc(1568, 1748, 128, 148, -1.25, 1.25, 52, TEAL_DARK)  # handle
    cv.polygon([(528, 1572), (1520, 1572), (1416, 1908), (632, 1908)], TEAL)
    cv.polygon([(528, 1572), (760, 1572), (700, 1908), (632, 1908)],
               TEAL_DARK)
    cv.ellipse(1024, 1572, 496, 118, PAPER)                  # rim
    cv.ellipse(1024, 1572, 452, 100, COFFEE)                 # coffee
    cv.ellipse(1024, 1566, 420, 88, COFFEE_DARK)
    # crescent moon in foam, with stars and a tiny Z
    cv.ellipse(946, 1568, 150, 66, FOAM)
    cv.ellipse(1006, 1552, 128, 58, COFFEE_DARK)
    star(cv, 1186, 1546, 34, FOAM)
    star(cv, 1268, 1596, 24, FOAM)
    star(cv, 1124, 1612, 20, FOAM)
    text(cv, "Z", 1330, 1536, 6, FOAM)
    cv.arc(1024, 1572, 452, 100, math.pi * 0.06, math.pi * 0.94, 10, FOAM)

    # steel pitcher in his wingtip, tilted mid-pour
    cv.polygon([(1466, 1216), (1732, 1306), (1668, 1524), (1428, 1452)],
               METAL)
    cv.polygon([(1466, 1216), (1560, 1250), (1500, 1480), (1428, 1452)],
               METAL_DARK)
    cv.polygon([(1466, 1216), (1732, 1306), (1706, 1362), (1448, 1280)],
               (214, 222, 226))
    cv.arc(1748, 1396, 74, 96, -1.2, 1.2, 26, METAL_DARK)     # handle
    cv.polygon([(1466, 1216), (1388, 1306), (1460, 1330)], METAL)  # spout
    # wobbly milk stream down into the moon
    pts = [(1412, 1318), (1366, 1396), (1338, 1468), (1296, 1536)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        cv.line(x1, y1, x2, y2, 26, FOAM)
    cv.ellipse(1296, 1546, 34, 16, FOAM)
    cv.ellipse(1352, 1436, 13, 18, FOAM)
    cv.ellipse(1318, 1500, 10, 14, FOAM)

    # steam curls rising past his sleeping face
    for sx, ph in ((700, 0.0), (820, 1.6)):
        for i in range(26):
            t = i / 25
            x = sx + 44 * math.sin(ph + t * 5.2)
            y = 1460 - t * 330
            cv.ellipse(x, y, 17 - t * 7, 17 - t * 7, PAPER, alpha=110)

    # scattered beans + a spoon on the counter
    for bx, by, deg in ((420, 1820, 24), (512, 1888, -38), (356, 1924, 70),
                        (1608, 1864, -20), (1696, 1932, 44), (1544, 1960, 8)):
        bean(cv, bx, by, deg)
    cv.line(1620, 1788, 1788, 1868, 20, METAL)
    cv.rot_ellipse(1818, 1882, 52, 34, 28, METAL)


# ---------------------------------------------------------------- output
def downsample(cv):
    """2048x2048 -> 1024x1024 by 2x2 box average."""
    out = bytearray(1024 * 1024 * 3)
    src = cv.px
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = r0 + W * 3
        o = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + x * 6
            i1 = r1 + x * 6
            j = o + x * 3
            out[j] = (src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2
            out[j + 1] = (src[i0 + 1] + src[i0 + 4] +
                          src[i1 + 1] + src[i1 + 4]) >> 2
            out[j + 2] = (src[i0 + 2] + src[i0 + 5] +
                          src[i1 + 2] + src[i1 + 5]) >> 2
    return bytes(out)


def write_png(path, rgb, w=1024, h=1024):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += rgb[y * w * 3:(y + 1) * w * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    cv = Canvas(W, H)
    draw(cv)
    rgb = downsample(cv)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "output")
        os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, rgb)
    print("wrote %s (%d bytes, 1024x1024)" % (path, size))


if __name__ == "__main__":
    main()
