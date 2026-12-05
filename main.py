#!/usr/bin/env python3
"""THE SUNDAY WIRE — one day, one wire, six dispatches.

A single newspaper-style page summing up Sunday 6 December 2026.
Pure Python 3 standard library only (struct / zlib / math / os).
No network, deterministic output: a 1024x1024 PNG at
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Composition: a masthead, a full-width illustrated lead banner
(dusk over the Strait of Hormuz), then one red telegraph wire running
down the centre of the page with five dispatch cards hanging off it,
alternating left and right, each stamped with its time and source.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# Hand-built 5x7 bitmap font. Each glyph is 7 rows of 5 bits, written as
# strings of '1' (ink) and '0' (blank). Only the characters the page needs.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '\u00b7': ("00000", "00000", "00000", "01100", "01100", "00000", "00000"),
    '\u2014': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '\u201c': ("01010", "01010", "00100", "00000", "00000", "00000", "00000"),
    '\u201d': ("01010", "01010", "01000", "00000", "00000", "00000", "00000"),
}
_UNKNOWN = ("01110", "10001", "10001", "10001", "10001", "10001", "01110")


def text_width(text, scale):
    """Pixel width of text at the given scale (6 units per char)."""
    return len(text) * 6 * scale


def wrap_text(text, scale, max_w):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(rgb)

    def rect(self, x, y, w, h, rgb):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(rgb) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x0, x1, y, rgb, thick=1):
        for t in range(thick):
            self.rect(min(x0, x1), y + t, abs(x1 - x0), 1, rgb)

    def vline(self, x, y0, y1, rgb, thick=1):
        for t in range(thick):
            self.rect(x + t, min(y0, y1), 1, abs(y1 - y0), rgb)

    def line(self, x0, y0, x1, y1, rgb, thick=1):
        dx, dy = x1 - x0, y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for s in range(steps + 1):
            x = x0 + dx * s // steps
            y = y0 + dy * s // steps
            self.rect(x - thick // 2, y - thick // 2, thick, thick, rgb)

    def circle(self, cx, cy, r, rgb, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, rgb)
                else:
                    if abs(math.sqrt(d2) - r) < 1.0:
                        self.set(xx, yy, rgb)

    def poly(self, pts, rgb):
        """Scanline fill of a simple polygon."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    if y1 != y0:
                        xs.append(x0 + (y - y0) * (x1 - x0) // (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(xs[k], y, xs[k + 1] - xs[k] + 1, 1, rgb)

    def vgrad(self, x, y, w, h, top, bot):
        for yy in range(h):
            t = yy / max(1, h - 1)
            rgb = tuple(int(top[c] + (bot[c] - top[c]) * t) for c in range(3))
            self.rect(x, y + yy, w, 1, rgb)

    def glyph(self, x, y, ch, scale, rgb):
        rows = FONT.get(ch, _UNKNOWN)
        for r, bits in enumerate(rows):
            for c, b in enumerate(bits):
                if b == '1':
                    self.rect(x + c * scale, y + r * scale, scale, scale, rgb)

    def text(self, x, y, s, scale, rgb, align="left"):
        if align == "center":
            x -= text_width(s, scale) // 2
        elif align == "right":
            x -= text_width(s, scale)
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, rgb)
            cx += 6 * scale
        return cx

    def para(self, x, y, s, scale, rgb, max_w, leading=None):
        """Wrapped paragraph; returns y just below the last line."""
        lh = leading if leading is not None else 9 * scale
        for line in wrap_text(s, scale, max_w):
            self.text(x, y, line, scale, rgb)
            y += lh
        return y


# ---------------------------------------------------------------- png out
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def save_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 230)   # newsprint cream
INK = (24, 24, 28)        # near-black ink
RED = (178, 34, 34)       # signal red — the wire
NAVY_TOP = (16, 28, 58)   # dusk sky, top
NAVY_BOT = (52, 74, 110)  # dusk sky, horizon
SEA = (18, 42, 66)        # strait water
SEA_LT = (96, 138, 168)   # wave streaks
SUN = (232, 116, 48)      # low sun
CARD = (255, 253, 247)    # dispatch card paper
CARD_EDGE = (24, 24, 28)
MUTED = (96, 92, 84)      # secondary text on cream
WHITE = (250, 248, 242)

# ---------------------------------------------------------------- stories
# All facts verified live on 6 Dec 2026 from AP / AFP reporting.
LEAD = {
    "tag": "STRAIT OF HORMUZ",
    "headline": ["F-16 GOES DOWN", "OVER THE STRAIT"],
    "body": ("A US F-16 went down over the Strait of Hormuz on "
             "Friday. The pilot ejected and was rescued by a drone "
             "boat. The cause is under investigation."),
    "source": "SOURCE: AP",
}

DISPATCHES = [
    {
        "num": "1", "when": "FRI 23:50", "tag": "FUJIAN, CHINA",
        "headline": "26 KILLED IN TUNNEL FIRE",
        "body": ("A truck caught fire in the Jikeng tunnel in Fujian late "
                 "Friday. 26 people were killed in the smoke."),
        "source": "SOURCE: AFP",
    },
    {
        "num": "2", "when": "FRI NIGHT", "tag": "BALOCHISTAN, PAKISTAN",
        "headline": "GUNMEN STORM COPPER MINE CAMP",
        "body": ("Fighters stormed the Reko Diq mine camp, killing five "
                 "and taking hostages. 950+ people were rescued."),
        "source": "SOURCE: AP",
    },
    {
        "num": "3", "when": "SAT MORNING", "tag": "RIYADH, SAUDI ARABIA",
        "headline": "MISSILE BOUND FOR RIYADH SHOT DOWN",
        "body": ("Saudi air defences stopped a Houthi missile and drone "
                 "bound for Riyadh on Saturday."),
        "source": "SOURCE: AFP",
    },
    {
        "num": "4", "when": "WED - SAT", "tag": "GAZA",
        "headline": "FLOODS SWAMP TENTS AS WINTER BITES",
        "body": ("Rain flooded Gaza tent camps housing 1.4 million "
                 "displaced people. Aid groups warn of disease."),
        "source": "SOURCE: AP",
    },
    {
        "num": "5", "when": "FRI NIGHT", "tag": "WASHINGTON",
        "headline": "WALTZ NAMED PRESS SECRETARY",
        "body": ("Trump named UN Ambassador Mike Waltz as the next White "
                 "House press secretary. He starts 1 January."),
        "source": "SOURCE: AP",
    },
]


# ---------------------------------------------------------------- drawing
def draw_masthead(cv):
    cv.text(512, 16, "THE SUNDAY WIRE", 7, INK, align="center")
    cv.hline(60, 964, 72, INK, 2)
    cv.text(512, 80, "SUNDAY 6 DECEMBER 2026", 3, RED, align="center")
    cv.text(60, 80, "ONE DAY", 2, MUTED)
    cv.text(964, 80, "SIX DISPATCHES", 2, MUTED, align="right")


def draw_lead(cv):
    x, y, w, h = 24, 104, 976, 296
    cv.vgrad(x, y, w, h, NAVY_TOP, NAVY_BOT)
    # thin frame
    cv.rect(x, y, w, 3, INK)
    cv.rect(x, y + h - 3, w, 3, INK)
    cv.rect(x, y, 3, h, INK)
    cv.rect(x + w - 3, y, 3, h, INK)
    # low sun over the strait
    cv.circle(830, 300, 44, SUN)
    cv.circle(830, 300, 30, (240, 150, 70))
    # low flat clouds (three overlapping puffs each), clear of the text
    for cx, cy in ((720, 118), (905, 134)):
        cv.circle(cx - 20, cy, 9, (120, 140, 175))
        cv.circle(cx, cy - 5, 12, (120, 140, 175))
        cv.circle(cx + 20, cy, 9, (120, 140, 175))
    # sea
    cv.rect(x + 3, 322, w - 6, 75, SEA)
    for wy, wl in ((336, 700), (352, 820), (368, 640), (384, 760)):
        cv.rect(60 + (wy % 3) * 40, wy, wl, 2, SEA_LT)
    # drone boat on the water (the rescue)
    bx, by = 700, 352
    cv.rect(bx, by, 64, 10, (12, 12, 14))
    cv.rect(bx + 8, by - 16, 4, 16, (12, 12, 14))
    cv.rect(bx + 26, by - 10, 18, 10, (12, 12, 14))
    cv.line(bx - 24, by + 14, bx - 2, by + 14, SEA_LT, 2)
    cv.line(bx + 66, by + 14, bx + 92, by + 14, SEA_LT, 2)
    # F-16 silhouette, banking over the strait (upper right, clear of text):
    # slender fuselage dart + swept-back wing + tail fin, all near-black.
    jx, jy = 600, 158
    jet = (10, 10, 12)
    cv.poly([(jx + 0, jy + 10), (jx + 190, jy + 4), (jx + 212, jy + 10),
             (jx + 190, jy + 16), (jx + 0, jy + 14)], jet)
    cv.poly([(jx + 92, jy + 12), (jx + 152, jy + 12), (jx + 122, jy + 54),
             (jx + 102, jy + 14)], jet)
    cv.poly([(jx + 8, jy + 10), (jx + 30, jy + 10), (jx + 16, jy - 12)],
            jet)
    cv.rect(jx + 150, jy + 5, 26, 5, (26, 26, 30))  # cockpit canopy
    # breaking ribbon
    cv.rect(x + 16, y + 14, 150, 30, RED)
    cv.text(x + 28, y + 21, "BREAKING", 2, WHITE)
    # headline + body over the sky, left side
    hy = y + 56
    for line in LEAD["headline"]:
        cv.text(x + 30, hy, line, 6, WHITE)
        hy += 46
    cv.para(x + 30, hy + 8, LEAD["body"], 3, (232, 236, 242), 700, leading=24)
    cv.text(x + 30, y + h - 30, LEAD["source"] + "  \u00b7  6 DECEMBER 2026",
            2, (200, 208, 220))


def draw_card(cv, d, x, y, w, h):
    cv.rect(x, y, w, h, CARD)
    # border
    cv.rect(x, y, w, 2, CARD_EDGE)
    cv.rect(x, y + h - 2, w, 2, CARD_EDGE)
    cv.rect(x, y, 2, h, CARD_EDGE)
    cv.rect(x + w - 2, y, 2, h, CARD_EDGE)
    # place tag chip
    tag = d["tag"]
    tw = text_width(tag, 2) + 16
    cv.rect(x + 14, y + 12, tw, 22, RED)
    cv.text(x + 22, y + 17, tag, 2, WHITE)
    # time stamp, top right
    cv.text(x + w - 14, y + 17, d["when"], 2, RED, align="right")
    # headline (up to 2 lines)
    hy = y + 42
    for line in wrap_text(d["headline"], 4, w - 28):
        cv.text(x + 14, hy, line, 4, INK)
        hy += 30
    # body (trimmed to 3 lines at this width)
    by = cv.para(x + 14, hy + 4, d["body"], 2, (52, 50, 46), w - 28,
                 leading=16)
    # source line pinned near the bottom
    cv.text(x + 14, y + h - 22, d["source"] + "  \u00b7  6 DECEMBER 2026",
            2, RED)


def draw_wire(cv):
    # the red wire down the centre, from the lead banner to the footer
    left_ys = [414, 602, 790]
    right_ys = [500, 688]
    cards = []
    for i, d in enumerate(DISPATCHES):
        if i % 2 == 0:  # left column: dispatches 1, 3, 5
            x = 24
            y = left_ys[i // 2]
        else:           # right column: dispatches 2, 4
            x = 536
            y = right_ys[i // 2]
        cards.append((d, x, y))
    for d, x, y in cards:
        draw_card(cv, d, x, y, 464, 180)
    # wire + connectors + numbered nodes drawn LAST so nothing covers them
    cv.vline(512, 404, 972, RED, 4)
    for d, x, y in cards:
        cy = y + 90
        if x < 512:
            cv.hline(x + 464, 512, cy, RED, 3)
        else:
            cv.hline(512, x, cy, RED, 3)
        cv.circle(512, cy, 17, RED)
        cv.circle(512, cy, 17, INK, fill=False)
        cv.text(512, cy - 8, d["num"], 2, WHITE, align="center")
    # footer
    cv.hline(60, 964, 982, INK, 2)
    cv.text(512, 994, "SOURCES: AP \u00b7 AFP \u00b7 REUTERS  —  ALL STORIES AS "
            "REPORTED ON SUNDAY 6 DECEMBER 2026", 2, MUTED, align="center")


def build(path):
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    draw_wire(cv)
    return save_png(cv, path)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(outdir, exist_ok=True)
    except OSError:
        outdir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(outdir, "entry.png")
    size = build(path)
    print("wrote %s (%dx%d, %d bytes)" % (path, W, H, size))


if __name__ == "__main__":
    main()
