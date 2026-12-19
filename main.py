"""Brewed to Perfection: a sleepy owl barista's first latte art.

Pure-stdlib scene (no PIL, no network, deterministic). Drawn on a
2048x2048 canvas with the bundled stdlib_draw toolkit and downsampled
to a 1024x1024 entry.png.

The gag, readable at thumbnail size: a huge-headed owl who should be
asleep at dawn is on his FIRST DAY behind the cafe counter -- one eye
shut, the other barely open under a heavy lid, Zzz drifting up, head
nodding -- while he pours steamed milk into an oversized foreground
cup. His very first latte art is not a heart: it is a tiny sleeping
owl face, closed eyes and all, mirroring its maker.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stdlib_draw as sd

W = H = 2048

# ---------------------------------------------------------------- palette
WALL_TOP = (46, 88, 92)
WALL_BOT = (26, 54, 62)
WALL_LINE = (34, 70, 76)
WOOD_DARK = (92, 56, 34)
WOOD = (138, 90, 52)
WOOD_LIGHT = (176, 124, 74)
WOOD_FRONT = (110, 68, 40)
CREAM = (250, 238, 214)
PAPER = (255, 248, 230)
OWL_BROWN = (150, 102, 62)
OWL_DARK = (104, 68, 40)
OWL_DEEP = (74, 47, 28)
OWL_BELLY = (243, 222, 182)
FACE = (250, 234, 200)
INK = (43, 30, 22)
APRON = (178, 62, 52)
APRON_DARK = (140, 44, 40)
TEAL = (38, 120, 122)
TEAL_DARK = (26, 88, 92)
RED = (196, 70, 56)
GOLD = (232, 176, 84)
COFFEE = (92, 54, 30)
COFFEE_DARK = (66, 38, 20)
FOAM = (252, 240, 214)
METAL = (178, 188, 194)
METAL_DARK = (110, 122, 130)
CHALK = (238, 242, 232)
BOARD = (42, 58, 54)
DAWN_TOP = (255, 196, 128)
DAWN_BOT = (255, 232, 186)
MOON = (255, 244, 196)
BLUSH = (238, 150, 128)
SLEEP_BLUE = (176, 216, 240)


# ---------------------------------------------------------------- helpers
def ell(cv, cx, cy, rx, ry, color, outline=None, ow=0):
    cv.ellipse(int(cx), int(cy), int(rx), int(ry), color,
               outline=outline, ow=int(ow))


def rot(cv, cx, cy, rx, ry, ang, color, outline=None, ow=0):
    cv.rotated_ellipse(int(cx), int(cy), int(rx), int(ry), ang, color,
                       outline=outline, ow=int(ow))


def line(cv, x0, y0, x1, y1, color, width):
    cv.thick_line(x0, y0, x1, y1, color, width)


def arc(cv, cx, cy, rx, ry, a0, a1, color, width):
    cv.arc(int(cx), int(cy), int(rx), int(ry), a0, a1, color, width)


def poly(cv, pts, color):
    cv.polygon([(float(x), float(y)) for x, y in pts], color)


def rrect(cv, x0, y0, x1, y1, r, color, outline=None, ow=0):
    cv.rounded_rect(int(x0), int(y0), int(x1), int(y1), int(r), color,
                    outline=outline, ow=int(ow))


# 5x7 bitmap font, only the glyphs this picture needs.
FONT = {
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    " ": ["00000"] * 7,
}


def draw_text(cv, text, cx, cy, cell, color, shadow=None):
    """Draw text centred on (cx, cy); cell = pixel size of one font cell."""
    width = len(text) * 6 * cell - cell
    x_start = cx - width / 2.0
    y_start = cy - 7 * cell / 2.0
    passes = [(shadow, cell * 0.45, cell * 0.45)] if shadow else []
    passes.append((color, 0, 0))
    for col, dx, dy in passes:
        for i, ch in enumerate(text):
            glyph = FONT[ch]
            gx = x_start + i * 6 * cell + dx
            for row_i, row in enumerate(glyph):
                for col_i, bit in enumerate(row):
                    if bit == "1":
                        x = gx + col_i * cell
                        y = y_start + row_i * cell + dy
                        rrect(cv, x, y, x + cell, y + cell,
                              max(2, cell // 3), col)


def bean(cv, cx, cy, ang, s=1.0):
    rot(cv, cx, cy, 30 * s, 20 * s, ang, (96, 58, 34),
        outline=(64, 38, 20), ow=4)
    th = math.radians(ang)
    dx, dy = math.cos(th) * 22 * s, math.sin(th) * 22 * s
    line(cv, cx - dx, cy - dy, cx + dx, cy + dy, (60, 36, 18), 6 * s)


def cup_on_shelf(cv, cx, cy, color, s=1.0):
    poly(cv, [(cx - 52 * s, cy - 40 * s), (cx + 52 * s, cy - 40 * s),
              (cx + 40 * s, cy + 42 * s), (cx - 40 * s, cy + 42 * s)], color)
    ell(cv, cx, cy - 40 * s, 52 * s, 13 * s, sd.tint(color, 0.25))
    arc(cv, cx + 62 * s, cy, 26 * s, 30 * s, -70, 70, color, 13 * s)


def jar(cv, cx, cy, w, h, fill, lid):
    rrect(cv, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 22, fill,
          outline=sd.shade(fill, 0.72), ow=6)
    rrect(cv, cx - w / 2 - 6, cy - h / 2 - 30, cx + w / 2 + 6,
          cy - h / 2 + 8, 14, lid)
    ell(cv, cx - w * 0.22, cy - h * 0.12, w * 0.10, h * 0.26,
        sd.tint(fill, 0.45))


# ---------------------------------------------------------------- scene
def draw_background(cv):
    stops = [(0.0, WALL_TOP), (0.55, (36, 72, 78)), (1.0, WALL_BOT)]
    sd.vgrad(cv, 0, 0, W, 1500, stops)
    # subtle brick courses on the cafe wall
    for y in range(90, 1480, 92):
        line(cv, 0, y, W, y, WALL_LINE, 5)
    rng = sd.LCG(4242)
    for row, y in enumerate(range(90, 1480, 92)):
        off = 130 if row % 2 else 0
        for x in range(off, W, 260):
            line(cv, x, y, x, y + 92, WALL_LINE, 5)
    sd.speckle(cv, 0, 0, W, 1500, 5200,
               [(52, 96, 100), (30, 62, 70), (62, 106, 106)],
               seed=11, rmin=1, rmax=3)
    del rng

    # --- arched dawn window, left: the sun is barely up, moon still out
    ell(cv, 318, 330, 252, 252, WOOD_DARK)
    cv.rect(66, 330, 570, 1010, WOOD_DARK)
    ell(cv, 318, 330, 218, 218, DAWN_TOP)
    sd.vgrad(cv, 100, 330, 536, 976,
             [(0.0, DAWN_TOP), (0.6, (255, 214, 152)), (1.0, DAWN_BOT)])
    # rising sun + hills + rooftops outside
    sd.radial_glow(cv, 318, 880, 300, 240, (255, 224, 150),
                   lambda y: sd.vgrad_color(
                       [(0.0, DAWN_TOP), (1.0, DAWN_BOT)], y, 330, 976),
                   inner=0.25, outer=1.0)
    ell(cv, 318, 905, 118, 118, (255, 238, 180))
    ell(cv, 190, 1010, 260, 130, (120, 96, 92))
    ell(cv, 470, 1030, 280, 150, (96, 76, 84))
    poly(cv, [(120, 976), (210, 900), (300, 976)], (84, 64, 76))
    poly(cv, [(330, 976), (440, 884), (536, 976)], (74, 58, 72))
    for wx, wy in [(196, 940), (430, 936), (468, 952)]:
        rrect(cv, wx, wy, wx + 26, wy + 34, 5, (255, 220, 130))
    # crescent moon: an owl should still be asleep
    ell(cv, 452, 268, 62, 62, MOON)
    ell(cv, 484, 248, 54, 54, DAWN_TOP)
    sd.sparkle(cv, 176, 238, 20, (255, 246, 210))
    sd.sparkle(cv, 268, 168, 14, (255, 246, 210))
    # window mullions + sill + plant
    line(cv, 318, 118, 318, 976, WOOD_DARK, 26)
    line(cv, 100, 560, 536, 560, WOOD_DARK, 24)
    rrect(cv, 44, 976, 592, 1032, 16, WOOD, outline=WOOD_DARK, ow=6)
    poly(cv, [(452, 976), (540, 976), (524, 892), (468, 892)], RED)
    for ang in (-50, -25, 0, 25, 50):
        th = math.radians(ang - 90)
        rot(cv, 496 + math.cos(th) * 52, 880 + math.sin(th) * 52,
            44, 17, ang - 90, (74, 140, 84))

    # --- chalk menu board, top right
    rrect(cv, 1470, 120, 1996, 560, 26, WOOD_DARK)
    rrect(cv, 1500, 150, 1966, 530, 18, BOARD)
    draw_text(cv, "MENU", 1733, 232, 15, CHALK)
    line(cv, 1580, 300, 1886, 300, GOLD, 8)
    rng = sd.LCG(99)
    for i, y in enumerate(range(348, 510, 54)):
        x = 1560
        while x < 1790:
            seg = rng.randint(46, 96)
            line(cv, x, y, min(x + seg, 1810), y, (206, 218, 206), 11)
            x += seg + 34
        for dx in range(0, 90, 30):
            ell(cv, 1852 + dx, y, 7, 7, (206, 218, 206))
        del i
    # chalk cup doodle
    arc(cv, 1608, 478, 34, 26, 0, 180, CHALK, 8)
    line(cv, 1574, 478, 1642, 478, CHALK, 8)

    # --- wall clock: five in the morning
    ell(cv, 1276, 300, 138, 138, WOOD_DARK)
    ell(cv, 1276, 300, 118, 118, PAPER)
    for k in range(12):
        a = math.radians(k * 30)
        r0 = 92 if k % 3 else 82
        line(cv, 1276 + math.sin(a) * r0, 300 - math.cos(a) * r0,
             1276 + math.sin(a) * 104, 300 - math.cos(a) * 104, INK, 9)
    line(cv, 1276, 300, 1276 + 58, 300 + 66, INK, 17)   # hour near 5
    line(cv, 1276, 300, 1276 + 16, 300 - 92, RED, 12)   # minute ~1
    ell(cv, 1276, 300, 17, 17, INK)

    # --- shelf with cups and jars, right of the window
    rrect(cv, 1300, 640, 2006, 682, 12, WOOD, outline=WOOD_DARK, ow=6)
    cup_on_shelf(cv, 1396, 596, TEAL)
    cup_on_shelf(cv, 1548, 596, RED)
    cup_on_shelf(cv, 1700, 596, GOLD)
    jar(cv, 1862, 566, 104, 132, (120, 76, 44), WOOD_DARK)
    jar(cv, 1966, 578, 76, 108, (226, 214, 190), TEAL_DARK)
    # hanging mugs under the shelf
    for mx, mc in [(1408, GOLD), (1560, TEAL), (1712, RED)]:
        line(cv, mx, 682, mx, 716, METAL_DARK, 8)
        cup_on_shelf(cv, mx, 762, mc, 0.82)

    # --- string lights across the top
    for i in range(9):
        t = i / 8.0
        x = 90 + t * (W - 180)
        y = 66 + math.sin(t * math.pi) * 96
        if i:
            pt = (i - 1) / 8.0
            line(cv, 90 + pt * (W - 180), 66 + math.sin(pt * math.pi) * 96,
                 x, y, (30, 44, 48), 7)
        line(cv, x, y, x, y + 30, (30, 44, 48), 7)
        sd.radial_glow(cv, int(x), int(y + 58), 92, 92, (255, 214, 140),
                       lambda yy: sd.vgrad_color(stops, yy, 0, 1500),
                       inner=0.12, outer=1.0)
        ell(cv, x, y + 58, 25, 31, (255, 226, 160), outline=GOLD, ow=5)

    # --- two pendant lamps
    for lx in (700, 1120):
        line(cv, lx, 0, lx, 150, INK, 10)
        sd.radial_glow(cv, lx, 300, 330, 300, (255, 206, 128),
                       lambda yy: sd.vgrad_color(stops, yy, 0, 1500),
                       inner=0.08, outer=1.0)
        poly(cv, [(lx - 118, 252), (lx + 118, 252), (lx + 52, 146),
                  (lx - 52, 146)], TEAL_DARK)
        ell(cv, lx, 252, 118, 26, TEAL)
        ell(cv, lx, 282, 40, 40, (255, 230, 170))


def draw_espresso_machine(cv):
    """Chunky machine at the right end of the counter, behind the cup."""
    x0, y0, x1, y1 = 1620, 900, 2024, 1408
    rrect(cv, x0, y0, x1, y1, 44, METAL, outline=METAL_DARK, ow=10)
    rrect(cv, x0 + 26, y0 + 30, x1 - 26, y0 + 150, 30, sd.tint(METAL, 0.3))
    # cups warming on top
    cup_on_shelf(cv, 1736, 856, CREAM, 0.9)
    cup_on_shelf(cv, 1888, 856, TEAL, 0.9)
    # pressure gauge
    ell(cv, 1760, 1128, 62, 62, PAPER, outline=METAL_DARK, ow=9)
    line(cv, 1760, 1128, 1796, 1092, RED, 11)
    ell(cv, 1760, 1128, 11, 11, INK)
    # buttons + lights
    for i, bc in enumerate([RED, GOLD, TEAL]):
        ell(cv, 1896 + i * 56, 1108, 19, 19, bc, outline=METAL_DARK, ow=5)
    # group head, portafilter, twin spouts, espresso stream
    rrect(cv, 1688, 1216, 1852, 1296, 20, METAL_DARK)
    line(cv, 1852, 1256, 1988, 1210, WOOD_DARK, 34)
    ell(cv, 1996, 1208, 30, 30, WOOD_DARK)
    for sx in (1736, 1804):
        line(cv, sx, 1296, sx - 8, 1340, METAL_DARK, 18)
        line(cv, sx - 8, 1340, sx - 8, 1396, COFFEE, 9)
    # steam wand + knob
    ell(cv, 1662, 1176, 30, 30, RED, outline=METAL_DARK, ow=6)
    sd.bezier(cv, (1650, 1200), (1586, 1290), (1600, 1360), (1572, 1418),
              METAL_DARK, 16)
    # drip tray
    rrect(cv, x0 + 18, 1396, x1 - 18, 1436, 14, METAL_DARK)
    for tx in range(x0 + 60, x1 - 40, 52):
        line(cv, tx, 1404, tx, 1428, METAL, 10)


def draw_owl_body(cv):
    """Body + apron behind the counter; head drawn separately."""
    # torso
    cv.grad_ellipse(880, 1330, 400, 430, OWL_BROWN, OWL_DARK,
                    outline=OWL_DEEP, ow=10)
    # belly
    ell(cv, 880, 1400, 262, 320, OWL_BELLY)
    # apron over the belly
    poly(cv, [(700, 1130), (1060, 1130), (1130, 1620), (630, 1620)], APRON)
    poly(cv, [(700, 1130), (1060, 1130), (1078, 1300), (682, 1300)],
         sd.tint(APRON, 0.10))
    line(cv, 700, 1130, 640, 1620, APRON_DARK, 14)
    line(cv, 1060, 1130, 1120, 1620, APRON_DARK, 14)
    # apron straps + pocket with a spoon and a pencil
    line(cv, 742, 1136, 800, 1010, APRON_DARK, 30)
    line(cv, 1018, 1136, 960, 1010, APRON_DARK, 30)
    rrect(cv, 790, 1336, 972, 1470, 22, APRON_DARK)
    rrect(cv, 806, 1352, 956, 1454, 16, sd.shade(APRON, 0.88))
    line(cv, 856, 1352, 840, 1288, METAL, 15)
    ell(cv, 838, 1272, 24, 32, METAL, outline=METAL_DARK, ow=5)
    line(cv, 916, 1352, 932, 1286, GOLD, 17)
    poly(cv, [(924, 1286), (940, 1286), (932, 1258)], INK)
    # feather scallops on the chest above the apron
    for row, yy in enumerate(range(1052, 1140, 44)):
        for xx in range(742 + (row % 2) * 44, 1030, 88):
            arc(cv, xx, yy, 40, 30, 15, 165, OWL_DARK, 9)
    # red bow tie at the throat
    poly(cv, [(880, 1052), (772, 998), (772, 1106)], RED)
    poly(cv, [(880, 1052), (988, 998), (988, 1106)], RED)
    ell(cv, 880, 1052, 34, 34, sd.shade(RED, 0.78))


def draw_owl_head(cv):
    """The star: huge nodding head, one eye shut, one eye barely open."""
    hx, hy = 862, 688
    # droopy ear tufts (asymmetric: he is nodding off)
    poly(cv, [(560, 470), (452, 250), (700, 356)], OWL_DARK)
    poly(cv, [(1150, 452), (1296, 292), (1036, 344)], OWL_DARK)
    poly(cv, [(566, 452), (500, 308), (668, 368)], OWL_BROWN)
    poly(cv, [(1140, 436), (1236, 330), (1052, 356)], OWL_BROWN)
    # head with gradient + fur edge
    cv.grad_ellipse(hx, hy, 438, 408, (172, 122, 76), OWL_DARK,
                    outline=OWL_DEEP, ow=12)
    sd.fur_tufts(cv, hx, hy, 438, 408, [OWL_DARK, OWL_BROWN], 64, 44,
                 seed=7, width=11)
    # speckled feather markings on the crown
    rng = sd.LCG(31337)
    for _ in range(90):
        a = rng.uniform(math.pi * 1.08, math.pi * 1.92)
        r = rng.uniform(0.55, 0.92)
        x = hx + math.cos(a) * 438 * r
        y = hy + math.sin(a) * 408 * r
        arc(cv, x, y, 26, 18, 15, 165, OWL_DARK, 8)
    # heart-shaped facial discs
    ell(cv, hx - 196, hy + 6, 218, 248, FACE)
    ell(cv, hx + 196, hy + 6, 218, 248, FACE)
    ell(cv, hx, hy + 150, 240, 190, FACE)
    ell(cv, hx - 196, hy + 6, 218, 248, FACE)
    ell(cv, hx + 196, hy + 6, 218, 248, FACE)
    # brow ridges sloping down toward the middle (sleepy + worried)
    line(cv, hx - 360, hy - 196, hx - 70, hy - 128, OWL_DEEP, 30)
    line(cv, hx + 360, hy - 214, hx + 70, hy - 140, OWL_DEEP, 30)

    # LEFT eye: fully shut, a heavy curved lid with lashes
    ell(cv, hx - 196, hy + 2, 128, 128, (255, 252, 244))
    arc(cv, hx - 196, hy - 26, 118, 104, 18, 162, INK, 26)
    for lx, ly, ang in [(-292, 44, 40), (-196, 76, 90), (-100, 44, 140)]:
        th = math.radians(ang)
        line(cv, hx + lx, hy + ly,
             hx + lx + math.cos(th) * 44, hy + ly + math.sin(th) * 44,
             INK, 15)
    # RIGHT eye: lid at 80%, a sliver of pupil peeking out underneath
    ell(cv, hx + 196, hy + 2, 128, 128, (255, 252, 244))
    ell(cv, hx + 196, hy + 58, 52, 52, (70, 42, 24))
    ell(cv, hx + 196, hy + 66, 30, 30, INK)
    ell(cv, hx + 182, hy + 52, 11, 11, PAPER)
    # heavy lid slab covering most of the eye, straight sleepy edge
    poly(cv, [(hx + 66, hy - 118), (hx + 326, hy - 118),
              (hx + 326, hy + 26), (hx + 66, hy + 52)], OWL_BROWN)
    ell(cv, hx + 196, hy - 118, 130, 62, OWL_BROWN)
    line(cv, hx + 66, hy + 50, hx + 326, hy + 24, INK, 22)
    for lx in (110, 196, 282):
        line(cv, hx + lx, hy + 40 - (lx - 110) * 0.12,
             hx + lx - 10, hy + 84 - (lx - 110) * 0.12, INK, 14)
    # dark eye bags under both eyes -- he has not slept
    arc(cv, hx - 196, hy + 96, 104, 62, 25, 155, (196, 150, 116), 20)
    arc(cv, hx + 196, hy + 108, 104, 62, 25, 155, (196, 150, 116), 20)
    arc(cv, hx - 196, hy + 126, 84, 50, 30, 150, (210, 168, 132), 14)
    arc(cv, hx + 196, hy + 138, 84, 50, 30, 150, (210, 168, 132), 14)

    # yawning beak: open oval with tongue, below and between the eyes
    ell(cv, hx + 6, hy + 216, 86, 74, (96, 44, 34), outline=GOLD, ow=16)
    ell(cv, hx + 6, hy + 248, 52, 36, (232, 120, 116))
    poly(cv, [(hx - 66, hy + 168), (hx + 78, hy + 168), (hx + 6, hy + 226)],
         GOLD)
    # blush
    sd.radial_glow(cv, hx - 330, hy + 190, 96, 66, BLUSH,
                   lambda y: FACE, inner=0.2, outer=1.0)
    sd.radial_glow(cv, hx + 338, hy + 176, 96, 66, BLUSH,
                   lambda y: FACE, inner=0.2, outer=1.0)

    # barista cap sliding sideways as he nods
    rot(cv, hx - 60, hy - 368, 300, 118, -13, TEAL, outline=TEAL_DARK, ow=10)
    rot(cv, hx - 60, hy - 398, 210, 84, -13, sd.tint(TEAL, 0.18))
    rot(cv, hx + 196, hy - 300, 168, 40, -13, TEAL_DARK)
    ell(cv, hx - 300, hy - 442, 44, 44, GOLD, outline=sd.shade(GOLD, 0.7),
        ow=6)
    # nodding motion arcs
    arc(cv, hx - 492, hy - 120, 90, 190, 120, 225, SLEEP_BLUE, 17)
    arc(cv, hx - 556, hy - 120, 90, 250, 128, 218, SLEEP_BLUE, 14)


def draw_zzz(cv):
    """Three Z's drifting up-right, growing as they float away."""
    for cx, cy, cell, col in [(1330, 640, 17, SLEEP_BLUE),
                               (1428, 500, 24, (196, 228, 248)),
                               (1552, 330, 33, PAPER)]:
        draw_text(cv, "Z", cx, cy, cell, col, shadow=(26, 54, 62))


def draw_counter(cv):
    # counter top with perspective, then the wooden front
    poly(cv, [(0, 1408), (W, 1408), (W, 1546), (0, 1546)], WOOD_LIGHT)
    poly(cv, [(0, 1408), (W, 1408), (W, 1444), (0, 1444)],
         sd.tint(WOOD_LIGHT, 0.22))
    cv.grad_rect(0, 1546, W, H, WOOD_FRONT, WOOD_DARK)
    # wood grain on the top
    rng = sd.LCG(2024)
    for _ in range(46):
        y = rng.randint(1420, 1534)
        x = rng.randint(0, 1500)
        ln = rng.randint(220, 520)
        sd.bezier(cv, (x, y), (x + ln * 0.3, y + rng.randint(-7, 7)),
                  (x + ln * 0.7, y + rng.randint(-7, 7)), (x + ln, y),
                  sd.shade(WOOD_LIGHT, 0.82), 6)
    # front panels + vertical grain
    for px in range(120, W, 470):
        rrect(cv, px, 1640, px + 360, 1960, 26, sd.shade(WOOD_FRONT, 0.9),
              outline=WOOD_DARK, ow=9)
    for _ in range(70):
        x = rng.randint(10, W - 10)
        y = rng.randint(1560, 1900)
        line(cv, x, y, x + rng.randint(-14, 14), y + rng.randint(70, 160),
             sd.shade(WOOD_FRONT, 0.8), 6)
    line(cv, 0, 1546, W, 1546, WOOD_DARK, 12)


def draw_left_wing_and_alarm(cv):
    """Left wing propping up his cheek; a ringing alarm clock beside him."""
    # wing from shoulder up to the cheek, feather lines along it
    rot(cv, 470, 1120, 120, 330, 24, OWL_BROWN, outline=OWL_DEEP, ow=9)
    rot(cv, 492, 1096, 82, 270, 24, sd.tint(OWL_BROWN, 0.12))
    for i in range(5):
        t = i / 4.0
        x = 430 + t * 110
        y = 1330 - t * 430
        arc(cv, x, y, 62, 44, 200, 330, OWL_DARK, 10)
    # wing-tip feathers splayed against the cheek
    for ang in (-64, -38, -12, 14):
        th = math.radians(ang)
        line(cv, 548, 902, 548 + math.cos(th) * 118,
             902 + math.sin(th) * 118, OWL_DARK, 30)
    ell(cv, 548, 902, 62, 62, OWL_BROWN)

    # alarm clock on the counter, bells ringing -- it is 5 AM
    sd.soft_shadow(cv, 296, 1496, 150, 34, 16, 10, (60, 36, 20), 0.4,
                   lambda y: WOOD_LIGHT)
    for bx, bang in [(196, -38), (396, 38)]:
        rot(cv, bx, 1252, 74, 46, bang, GOLD, outline=sd.shade(GOLD, 0.68),
            ow=7)
        line(cv, 296, 1306, bx, 1266, METAL_DARK, 16)
    ell(cv, 296, 1388, 148, 148, RED, outline=sd.shade(RED, 0.68), ow=10)
    ell(cv, 296, 1388, 118, 118, PAPER)
    for k in range(12):
        a = math.radians(k * 30)
        line(cv, 296 + math.sin(a) * 92, 1388 - math.cos(a) * 92,
             296 + math.sin(a) * 106, 1388 - math.cos(a) * 106, INK, 9)
    line(cv, 296, 1388, 296 + 52, 1388 + 60, INK, 16)
    line(cv, 296, 1388, 296, 1388 - 88, INK, 12)
    ell(cv, 296, 1388, 15, 15, RED)
    line(cv, 226, 1512, 196, 1562, METAL_DARK, 18)
    line(cv, 366, 1512, 396, 1562, METAL_DARK, 18)
    # ringing motion arcs
    arc(cv, 128, 1300, 52, 92, 110, 240, GOLD, 14)
    arc(cv, 464, 1300, 52, 92, -60, 70, GOLD, 14)


def draw_big_cup(cv):
    """Oversized foreground cup; the latte art is a sleeping owl face."""
    cx, top_y = 1408, 1566
    sd.soft_shadow(cv, cx, 1906, 470, 74, 26, 16, (52, 32, 18), 0.45,
                   lambda y: sd.mix(WOOD_FRONT, WOOD_DARK, 0.4))
    # saucer
    ell(cv, cx, 1888, 492, 104, sd.shade(CREAM, 0.82), outline=TEAL_DARK,
        ow=8)
    ell(cv, cx, 1872, 492, 100, CREAM)
    ell(cv, cx, 1872, 330, 64, sd.shade(CREAM, 0.9))
    # cup body (big trapezoid with a belly curve)
    poly(cv, [(cx - 392, top_y), (cx + 392, top_y), (cx + 316, 1846),
              (cx - 316, 1846)], CREAM)
    ell(cv, cx, 1846, 316, 66, CREAM)
    poly(cv, [(cx - 392, top_y), (cx - 268, top_y), (cx - 216, 1846),
              (cx - 316, 1846)], sd.shade(CREAM, 0.9))
    poly(cv, [(cx + 268, top_y), (cx + 392, top_y), (cx + 316, 1846),
              (cx + 216, 1846)], sd.shade(CREAM, 0.86))
    # teal band + red pinstripe around the cup
    poly(cv, [(cx - 362, 1696), (cx + 362, 1696), (cx + 340, 1796),
              (cx - 340, 1796)], TEAL)
    poly(cv, [(cx - 370, 1664), (cx + 370, 1664), (cx + 366, 1696),
              (cx - 366, 1696)], RED)
    # tiny crescent moon printed on the band
    ell(cv, cx, 1746, 42, 42, MOON)
    ell(cv, cx + 22, 1732, 36, 36, TEAL)
    sd.sparkle(cv, cx - 150, 1746, 17, MOON)
    sd.sparkle(cv, cx + 150, 1746, 17, MOON)
    # handle on the right
    arc(cv, cx + 452, 1706, 118, 138, -78, 78, CREAM, 62)
    arc(cv, cx + 452, 1706, 118, 138, -78, 78, sd.shade(CREAM, 0.88), 26)
    # coffee surface
    ell(cv, cx, top_y, 392, 122, COFFEE_DARK)
    ell(cv, cx, top_y - 6, 372, 112, COFFEE)
    # foam swirls around the edge
    arc(cv, cx, top_y - 6, 322, 92, 150, 330, FOAM, 17)
    arc(cv, cx, top_y - 6, 322, 92, -30, 60, FOAM, 17)
    arc(cv, cx, top_y - 6, 262, 72, 190, 300, sd.tint(COFFEE, 0.35), 13)
    # --- the latte art: a tiny sleeping owl face in foam
    fx, fy = cx - 8, top_y - 10
    poly(cv, [(fx - 150, fy - 34), (fx - 196, fy - 96), (fx - 84, fy - 66)],
         FOAM)
    poly(cv, [(fx + 150, fy - 34), (fx + 196, fy - 96), (fx + 84, fy - 66)],
         FOAM)
    ell(cv, fx, fy, 168, 82, FOAM)
    ell(cv, fx - 72, fy - 6, 76, 52, sd.tint(FOAM, 0.35))
    ell(cv, fx + 72, fy - 6, 76, 52, sd.tint(FOAM, 0.35))
    # both foam eyes closed in happy sleepy arcs
    arc(cv, fx - 72, fy - 22, 46, 34, 20, 160, COFFEE_DARK, 15)
    arc(cv, fx + 72, fy - 22, 46, 34, 20, 160, COFFEE_DARK, 15)
    # tiny foam beak + blush dots + a foam Z beside the head
    poly(cv, [(fx - 26, fy + 16), (fx + 26, fy + 16), (fx, fy + 46)],
         (214, 150, 84))
    ell(cv, fx - 122, fy + 30, 22, 13, (238, 178, 140))
    ell(cv, fx + 122, fy + 30, 22, 13, (238, 178, 140))
    draw_text(cv, "Z", fx + 262, fy - 44, 11, FOAM)
    # a small foam heart that gave up and fell sideways
    rot(cv, fx - 268, fy + 26, 34, 26, 38, FOAM)
    rot(cv, fx - 238, fy + 2, 30, 24, 38, FOAM)
    poly(cv, [(fx - 296, fy + 22), (fx - 220, fy - 16), (fx - 232, fy + 58)],
         FOAM)
    return cx, top_y


def draw_pouring_wing(cv, cup_cx, cup_top):
    """Right wing holding the milk pitcher; a wobbly sleepy pour."""
    # wing reaching from the body across to the pitcher
    rot(cv, 1196, 1246, 300, 108, 18, OWL_BROWN, outline=OWL_DEEP, ow=9)
    rot(cv, 1196, 1228, 258, 76, 18, sd.tint(OWL_BROWN, 0.12))
    for i in range(4):
        t = i / 3.0
        arc(cv, 1030 + t * 300, 1188 + t * 96, 58, 40, 200, 330,
            OWL_DARK, 10)
    # milk pitcher, tilted, above the cup
    px, py = 1330, 1246
    poly(cv, [(px - 118, py - 108), (px + 128, py - 140), (px + 96, py + 128),
              (px - 84, py + 128)], METAL)
    poly(cv, [(px - 118, py - 108), (px - 44, py - 118), (px - 30, py + 128),
              (px - 84, py + 128)], sd.tint(METAL, 0.35))
    poly(cv, [(px + 62, py - 130), (px + 128, py - 140), (px + 96, py + 128),
              (px + 44, py + 128)], METAL_DARK)
    ell(cv, px + 4, py - 122, 122, 34, sd.tint(METAL, 0.45))
    ell(cv, px + 4, py - 124, 100, 26, FOAM)
    # spout lip pointing at the cup + handle
    poly(cv, [(px + 96, py - 128), (px + 196, py - 84), (px + 110, py - 52)],
         METAL)
    arc(cv, px - 152, py + 6, 62, 92, 96, 264, METAL_DARK, 26)
    # wing-tip feathers gripping the pitcher
    for ang in (-30, -6, 18, 42):
        th = math.radians(ang)
        line(cv, px - 96, py + 92, px - 96 + math.cos(th) * 104,
             py + 92 + math.sin(th) * 104, OWL_DARK, 28)
    ell(cv, px - 96, py + 92, 54, 54, OWL_BROWN)
    # the wobbly milk stream: it wavers because he is half asleep
    sx, sy = px + 188, py - 76
    tx, ty = cup_cx + 128, cup_top - 66
    sd.bezier(cv, (sx, sy), (sx + 74, sy + 130), (tx - 96, ty - 150),
              (tx, ty), FOAM, 30)
    sd.bezier(cv, (sx, sy), (sx + 74, sy + 130), (tx - 96, ty - 150),
              (tx, ty), PAPER, 15)
    # stray droplets + a splash crown where the stream lands
    for dx, dy, r in [(64, 120, 15), (-38, 210, 12), (88, 262, 11),
                      (-70, 320, 10)]:
        ell(cv, sx + dx, sy + dy, r, r + 6, FOAM)
    for ang in (-130, -95, -60, -25):
        th = math.radians(ang)
        line(cv, tx, ty, tx + math.cos(th) * 62, ty + math.sin(th) * 62,
             FOAM, 13)
    ell(cv, tx, ty + 8, 58, 18, FOAM)
    # steam curls rising off the cup, one shaped like a sleepy swirl
    for sx2, sway in [(cup_cx - 210, -60), (cup_cx + 30, 70),
                      (cup_cx + 250, -46)]:
        sd.bezier(cv, (sx2, cup_top - 120), (sx2 + sway, cup_top - 240),
                  (sx2 - sway, cup_top - 340), (sx2 + sway * 0.5,
                                                 cup_top - 452),
                  (240, 244, 240), 17)


def draw_foreground_props(cv):
    # croissant on a plate, bottom left
    sd.soft_shadow(cv, 330, 1876, 270, 52, 18, 12, (52, 32, 18), 0.42,
                   lambda y: sd.mix(WOOD_FRONT, WOOD_DARK, 0.4))
    ell(cv, 330, 1856, 286, 82, sd.shade(CREAM, 0.84), outline=TEAL_DARK,
        ow=7)
    ell(cv, 330, 1844, 286, 78, CREAM)
    for i, (dx, s) in enumerate([(-150, 0.72), (-78, 0.92), (0, 1.0),
                                 (78, 0.92), (150, 0.72)]):
        rot(cv, 330 + dx, 1808 - (26 if i in (0, 4) else 0),
            76 * s, 62 * s, (i - 2) * 16, (222, 158, 84),
            outline=(168, 104, 48), ow=6)
        arc(cv, 330 + dx, 1796 - (26 if i in (0, 4) else 0), 44 * s, 36 * s,
            200, 330, (186, 122, 60), 9)
    # spoon beside the plate
    line(cv, 612, 1906, 724, 1826, METAL, 20)
    rot(cv, 752, 1808, 46, 32, -36, METAL, outline=METAL_DARK, ow=5)
    # sugar cubes + scattered coffee beans on the counter
    for cx, cy, ang in [(820, 1888, 8), (892, 1912, -10), (856, 1846, 16)]:
        rot(cv, cx, cy, 42, 42, ang, PAPER, outline=(206, 196, 178), ow=6)
    rng = sd.LCG(777)
    for _ in range(26):
        x = rng.randint(90, 1960)
        y = rng.randint(1576, 1996)
        if 880 < x < 1960 and y > 1460:
            continue  # keep the big cup's saucer clear
        if x < 700 and y > 1700:
            continue  # keep the croissant plate clear
        bean(cv, x, y, rng.randint(0, 179), rng.uniform(0.7, 1.05))
    # milk carton waiting its turn, far left on the counter top
    poly(cv, [(96, 1330), (196, 1282), (296, 1330), (296, 1506),
              (96, 1506)], PAPER)
    poly(cv, [(96, 1330), (196, 1282), (296, 1330)], TEAL)
    poly(cv, [(96, 1406), (296, 1406), (296, 1506), (96, 1506)],
         sd.tint(TEAL, 0.25))
    ell(cv, 196, 1456, 44, 44, PAPER)
    ell(cv, 182, 1444, 12, 16, INK)
    ell(cv, 212, 1444, 12, 16, INK)
    arc(cv, 196, 1462, 24, 18, 20, 160, INK, 8)
    # stack of takeaway cups, far right
    for i in range(3):
        y = 1368 - i * 74
        poly(cv, [(1908, y), (2004, y), (1988, y + 108), (1924, y + 108)],
             PAPER if i % 2 == 0 else sd.shade(PAPER, 0.92))
        rrect(cv, 1900, y - 18, 2012, y + 8, 10, TEAL_DARK)


def draw_solid_text(cv, text, cx, cy, cell, color, shadow=None):
    """Solid block letters (badge + Zzz) that stay readable as thumbnails.

    The dotted draw_text suits chalk on the menu board, but the two
    story beats -- FIRST DAY and the drifting Zzz -- need solid strokes.
    """
    width = len(text) * 6 * cell - cell
    x_start = cx - width / 2.0
    y_start = cy - 7 * cell / 2.0
    passes = [(shadow, cell * 0.32, cell * 0.32)] if shadow else []
    passes.append((color, 0, 0))
    for col, dx, dy in passes:
        for i, ch in enumerate(text):
            glyph = FONT[ch]
            gx = x_start + i * 6 * cell + dx
            for row_i, row in enumerate(glyph):
                for col_i, bit in enumerate(row):
                    if bit == "1":
                        x = gx + col_i * cell
                        y = y_start + row_i * cell + dy
                        cv.rect(int(x), int(y), int(x + cell),
                                int(y + cell), col)


def draw_name_tag(cv):
    """Big FIRST DAY badge pinned to the apron -- the story in two words.

    Drawn last, in front of both wings, wide enough that the solid
    lettering fits inside the badge with margin on every side.
    """
    cx, cy = 880, 1258
    rrect(cv, cx - 330, cy - 82, cx + 330, cy + 82, 36, PAPER,
          outline=INK, ow=10)
    rrect(cv, cx - 330, cy - 82, cx + 330, cy - 32, 32, RED)
    cv.rect(cx - 330, cy - 66, cx + 330, cy - 32, RED)
    ell(cv, cx - 286, cy - 57, 15, 15, GOLD, outline=sd.shade(GOLD, 0.65),
        ow=4)
    ell(cv, cx + 286, cy - 57, 15, 15, GOLD, outline=sd.shade(GOLD, 0.65),
        ow=4)
    draw_solid_text(cv, "FIRST DAY", cx, cy + 28, 11, INK)


def draw_sleepy_zzz(cv):
    """Zzz drifting up-left across the dawn window, away from the menu.

    Deep teal on the peach sunrise stays readable, and the trail no
    longer crosses the chalkboard or the shelf.
    """
    for cx, cy, cell in [(492, 492, 13), (390, 350, 19), (250, 190, 26)]:
        draw_solid_text(cv, "Z", cx, cy, cell, TEAL_DARK, shadow=CREAM)


def main():
    cv = sd.Canvas(W, H, WALL_BOT)
    draw_background(cv)
    draw_espresso_machine(cv)
    draw_owl_body(cv)
    draw_owl_head(cv)
    draw_sleepy_zzz(cv)
    draw_counter(cv)
    # foreground props first so the ringing alarm clock (drawn with the
    # left wing) sits in front of the milk carton, not behind it
    draw_foreground_props(cv)
    draw_left_wing_and_alarm(cv)
    cup_cx, cup_top = draw_big_cup(cv)
    draw_pouring_wing(cv, cup_cx, cup_top)
    draw_name_tag(cv)
    # gentle paper grain over everything, then a few warm sparkles
    sd.speckle(cv, 0, 0, W, H, 3600,
               [(255, 244, 222), (70, 48, 34), (240, 220, 190)],
               seed=20261220, rmin=1, rmax=2)
    for sx, sy, s in [(1246, 880, 22), (640, 420, 18), (1860, 760, 20),
                      (430, 1180, 16)]:
        sd.sparkle(cv, sx, sy, s, (255, 236, 190))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        if os.path.isdir("/output") and os.access("/output", os.W_OK):
            out_dir = "/output"
        else:
            out_dir = os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "output")
    os.makedirs(out_dir, exist_ok=True)
    sd.save(cv, os.path.join(out_dir, "entry.png"), 1024, 1024)


if __name__ == "__main__":
    main()
