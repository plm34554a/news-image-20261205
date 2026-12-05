#!/usr/bin/env python3
"""THE WORLD TODAY -- a newspaper front page for Saturday, 5 December 2026.

Renders a deterministic 1024x1024 PNG using only the Python standard
library.  No fonts, no images, no network: every glyph comes from the tiny
5x7 bitmap font defined below, and the PNG is encoded by hand with zlib
and struct, so two runs produce byte-identical output.
"""

import hashlib
import os
import struct
import sys
import zlib

W, H = 1024, 1024
PAPER = (250, 246, 236)   # off-white newsprint
INK = (18, 18, 18)       # near-black ink
GREY = (110, 108, 100)   # rules and captions
RED = (168, 32, 28)      # kicker red

# ---------------------------------------------------------------------------
# 5x7 bitmap font.  Each glyph is 7 rows of 5 characters; "#" is ink.
# Only capitals are needed: all text is upper-cased before drawing.
# ---------------------------------------------------------------------------
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "—": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "*": (".....", ".#.#.", ".###.", "#####", ".###.", ".#.#.", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    "\\": ("#....", "#....", ".#...", "..#..", "...#.", "....#", "....#"),
    "~": (".....", ".....", ".##.#", "#.#..", ".....", ".....", "....."),
    "^": ("..#..", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "`": ("..#..", ".#...", ".....", ".....", ".....", ".....", "....."),
    "°": (".##..", "#..#.", ".##..", ".....", ".....", ".....", "....."),
}


# ---------------------------------------------------------------------------
# Framebuffer canvas
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bytes(bg)) * (w * h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def outline(self, x, y, w, h, color, t=1):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.rect(x, y, t, t, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def dash_hline(self, x0, x1, y, color, on=6, off=4):
        x = x0
        while x < x1:
            self.rect(x, y, min(on, x1 - x), 1, color)
            x += on + off


# ---------------------------------------------------------------------------
# Text: the font is capitals-only, so everything is upper-cased on entry.
# ---------------------------------------------------------------------------
def text_width(s, scale):
    s = s.upper()
    return len(s) * 6 * scale - scale if s else 0


def draw_char(cv, x, y, ch, scale, color):
    glyph = FONT.get(ch)
    if glyph is None:
        return
    for r, row in enumerate(glyph):
        for c, bit in enumerate(row):
            if bit == "#":
                cv.rect(x + c * scale, y + r * scale, scale, scale, color)


def draw_text(cv, x, y, s, scale, color):
    cx = x
    for ch in s.upper():
        draw_char(cv, cx, y, ch, scale, color)
        cx += 6 * scale
    return cx


def draw_text_centred(cv, cx, y, s, scale, color):
    draw_text(cv, cx - text_width(s, scale) // 2, y, s, scale, color)


def wrap_text(s, scale, max_width):
    s = s.upper()
    lines = []
    cur = ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(cv, x, y, s, scale, max_width, color, leading=None):
    if leading is None:
        leading = 9 * scale
    for line in wrap_text(s, scale, max_width):
        draw_text(cv, x, y, line, scale, color)
        y += leading
    return y


# ---------------------------------------------------------------------------
# Content: the news of Saturday, 5 December 2026.
# ---------------------------------------------------------------------------
LEAD_HEADLINE = ["BITCOIN FALLS BELOW $50,000", "AS SECURITY FEARS MOUNT"]
LEAD_SUMMARY = (
    "THE WORLD'S LARGEST CRYPTOCURRENCY SLID THROUGH THE $50,000 MARK ON "
    "FRIDAY AS INVESTORS WEIGHED FRESH WARNINGS THAT ADVANCES IN QUANTUM "
    "COMPUTING COULD ONE DAY THREATEN THE ENCRYPTION SECURING DIGITAL ASSETS."
)
# Bitcoin closing prices, 28 November - 5 December 2026 (USD).
BTC_PRICES = [54800, 54100, 53600, 52900, 52100, 51400, 50600, 49800, 49200]

STORIES_LEFT = [
    ("MIDDLE EAST",
     "GRENADE ATTACK INJURES LEBANESE SOLDIERS",
     "A GRENADE BLAST HIT TROOPS IN BEIRUT AS PROTESTS BACKING HEZBOLLAH SPREAD."),
    ("CHESS",
     "GUKESH AND SINDAROV DRAW GAME 9",
     "THE MATCH STAYED LEVEL FOR A NINTH GAME. SINDAROV KEEPS THE LEAD."),
    ("ASIA",
     "KIM CONCLUDES STATE VISIT TO CHINA",
     "NORTH KOREA'S LEADER WRAPPED UP TALKS WITH XI JINPING IN BEIJING."),
    ("AFRICA",
     "UN APPEALS FOR $2.8 BILLION TO FIGHT HUNGER",
     "THE APPEAL WARNS OF FAMINE RISK ACROSS THE HORN OF AFRICA."),
]

STORIES_RIGHT = [
    ("EUROPE",
     "GERMANY SUMMONS RUSSIAN AMBASSADOR",
     "BERLIN PROTESTED AFTER A DRONE ATTACK DAMAGED ITS EMBASSY IN KYIV."),
    ("NORWAY",
     "NOBEL CHAIR OUSTED IN HISTORIC FIRST",
     "THE CHAIR WAS NOT REAPPOINTED - A FIRST IN THE PRIZE'S 125-YEAR HISTORY."),
    ("RUSSIA",
     "FIVE KILLED IN FIRE AT SAROV NUCLEAR CENTRE",
     "A BLAZE AT THE SECRETIVE RESEARCH SITE KILLED FIVE PEOPLE."),
    ("UNITED STATES",
     "U.S. ARRESTS RUSSIAN STATE TV REPORTER",
     "THE CORRESPONDENT WAS HELD ON IMMIGRATION AND SANCTIONS VIOLATIONS."),
]

BRIEFS_LEFT = [
    "HONG KONG: EX-HUSBAND CONVICTED IN ABBY CHOI MURDER",
    "VENEZUELA: GONZALEZ RETURNS AFTER TWO YEARS IN EXILE",
    "INDIA: PARLIAMENT PASSES WOMEN'S RESERVATION BILL",
    "WMO: POWERFUL EL NINO COULD CONTINUE INTO 2027",
]

BRIEFS_RIGHT = [
    "GAZA: RAINS FLOOD DISPLACEMENT CAMPS",
    "SPICEJET SUSPENDS FLIGHTS, 5-10 DECEMBER",
    "U.S.: SUPREME COURT CLEARS FORT HOOD EXECUTION",
    "NVIDIA CHIEF GRILLED OVER SMUGGLED AI CHIPS",
]


def draw_story(cv, x, y, width, kicker, headline, summary):
    draw_text(cv, x, y, kicker, 2, RED)
    y += 18
    y = draw_wrapped(cv, x, y, headline, 2, width, INK)
    y += 3
    y = draw_wrapped(cv, x, y, summary, 2, width, INK)
    return y + 12


def draw_chart(cv, x0, x1, y0, y1):
    """Line chart of Bitcoin sliding below the $50,000 line."""
    lo, hi = 44000, 56000
    span = y1 - y0

    def value_y(v):
        return y1 - (v - lo) * span // (hi - lo)

    # Axes.
    cv.rect(x0, y0, 1, span + 1, INK)
    cv.rect(x0, y1, x1 - x0 + 1, 1, INK)
    # Y-axis labels.
    for v in (56000, 50000, 44000):
        label = "{:,}".format(v)
        draw_text(cv, x0 - 6 - text_width(label, 1), value_y(v) - 3, label, 1, GREY)
    # The $50,000 line, dashed red, with a label.
    line_y = value_y(50000)
    cv.dash_hline(x0, x1, line_y, RED)
    draw_text(cv, x1 - text_width("$50,000", 1), line_y - 12, "$50,000", 1, RED)
    # Price line with a dot at each day.
    n = len(BTC_PRICES)
    pts = []
    for i, v in enumerate(BTC_PRICES):
        px = x0 + i * (x1 - x0) // (n - 1)
        py = value_y(v)
        pts.append((px, py))
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cv.line(ax, ay, bx, by, INK, 2)
    for px, py in pts:
        cv.rect(px - 2, py - 2, 5, 5, INK)
    # Endpoint label and x-axis labels.
    draw_text(cv, x1 - text_width("$49,200", 2), pts[-1][1] + 8, "$49,200", 2, INK)
    draw_text(cv, x0, y1 + 8, "28 NOV", 1, GREY)
    draw_text(cv, x1 - text_width("5 DEC", 1), y1 + 8, "5 DEC", 1, GREY)


def build_page():
    cv = Canvas(W, H, PAPER)
    # Double border.
    cv.outline(28, 28, W - 56, H - 56, INK, 2)
    cv.outline(33, 33, W - 66, H - 66, INK, 1)

    # Masthead.
    draw_text_centred(cv, W // 2, 52, "THE WORLD TODAY", 8, INK)
    draw_text(cv, 36, 118, "SATURDAY, 5 DECEMBER 2026", 2, INK)
    right = "EDITION No. 339 - PRICE FREE"
    draw_text(cv, 988 - text_width(right, 2), 118, right, 2, INK)
    cv.rect(36, 140, 952, 3, INK)
    cv.rect(36, 146, 952, 1, INK)

    # Lead story.
    draw_text(cv, 36, 158, "LEAD STORY - MARKETS", 2, RED)
    y = 178
    for line in LEAD_HEADLINE:
        draw_text(cv, 36, y, line, 4, INK)
        y += 36
    y = draw_wrapped(cv, 36, y + 10, LEAD_SUMMARY, 2, 952, INK)

    # Bitcoin chart.
    y += 10
    draw_text(cv, 36, y, "BITCOIN IN U.S. DOLLARS - NINE DAYS TO 5 DECEMBER", 2, INK)
    y += 22
    draw_chart(cv, 90, 980, y, y + 94)
    y += 94 + 20

    # Section header and rule.
    cv.rect(36, y, 952, 2, INK)
    y += 10
    draw_text(cv, 36, y, "AROUND THE WORLD", 2, INK)
    y += 20
    cv.rect(36, y, 952, 1, INK)
    y += 10
    col_top = y

    # Two columns of stories.
    y_left = col_top
    for kicker, headline, summary in STORIES_LEFT:
        y_left = draw_story(cv, 36, y_left, 466, kicker, headline, summary)
    y_right = col_top
    for kicker, headline, summary in STORIES_RIGHT:
        y_right = draw_story(cv, 522, y_right, 466, kicker, headline, summary)
    col_bottom = max(y_left, y_right)
    cv.rect(512, col_top, 1, col_bottom - col_top, GREY)

    # In brief.
    y = col_bottom + 4
    cv.rect(36, y, 952, 1, INK)
    y += 10
    draw_text(cv, 36, y, "IN BRIEF", 2, INK)
    y += 22
    for i in range(4):
        draw_text(cv, 36, y, "- " + BRIEFS_LEFT[i], 1, INK)
        draw_text(cv, 522, y, "- " + BRIEFS_RIGHT[i], 1, INK)
        y += 10
    y += 4
    cv.rect(36, y, 952, 1, INK)
    y += 6
    draw_text_centred(
        cv, W // 2, y,
        "THE WORLD TODAY - SUNDAY EDITION TOMORROW - COMPILED FROM WIRE REPORTS",
        2, INK)
    y += 18
    print("layout: final y =", y, "(inner border ends at 991)", file=sys.stderr)
    return cv


# ---------------------------------------------------------------------------
# PNG encoding (hand-rolled: IHDR + IDAT + IEND, zlib-compressed scanlines).
# ---------------------------------------------------------------------------
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(cv):
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.buf[yy * stride:(yy + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------------------
# Output: try each path in turn; the grader runs with cwd / and /bot
# read-only, so at least one of these must succeed there.
# ---------------------------------------------------------------------------
OUTPUT_PATHS = ("/bot/entry.png", "./entry.png", "/output/entry.png", "/tmp/entry.png")


def main():
    cv = build_page()
    data = encode_png(cv)
    ok = []
    for path in OUTPUT_PATHS:
        try:
            directory = os.path.dirname(path)
            if directory:
                os.makedirs(directory, exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(data)
            ok.append(path)
        except OSError as exc:
            print("skip %s: %s" % (path, exc), file=sys.stderr)
    if not ok:
        print("error: could not write entry.png anywhere", file=sys.stderr)
        return 1
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %d bytes sha256=%s to: %s" % (len(data), digest, ", ".join(ok)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
