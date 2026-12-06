#!/usr/bin/env python3
"""World news of Sunday 6 December 2026, summed up in one image.

Pure stdlib. Draws a newspaper front page (1024x1024) with a hand-made
stroke font and a hand-written PNG encoder. No network, no fonts, no Pillow.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (20, 33, 61)
WHITE = (255, 255, 255)
RED = (179, 32, 44)
GOLD = (176, 141, 30)
GREY = (92, 98, 112)
DARKGREY = (60, 64, 74)
ORANGE = (214, 96, 20)
GREEN = (32, 120, 72)
TEAL = (18, 110, 120)
NAVY2 = (38, 64, 110)

# --- stroke font: each glyph is a list of polylines; each polyline is a
# string of space-separated "xy" tokens on a 5 wide x 7 tall grid. -------
FONT = {
    "A": ["06 20 46", "14 34"],
    "B": ["00 06", "00 30 41 42 33 03", "03 33 44 45 36 06"],
    "C": ["41 30 10 01 05 16 36 45"],
    "D": ["00 06", "00 30 41 45 36 06"],
    "E": ["00 06", "00 40", "03 33", "06 46"],
    "F": ["00 06", "00 40", "03 33"],
    "G": ["41 30 10 01 05 16 36 45 43 23"],
    "H": ["00 06", "40 46", "03 43"],
    "I": ["00 40", "20 26", "06 46"],
    "J": ["10 40", "30 35 26 16 05"],
    "K": ["00 06", "40 03", "13 46"],
    "L": ["00 06", "06 46"],
    "M": ["06 00 23 40 46"],
    "N": ["06 00 46 40"],
    "O": ["10 30 41 45 36 16 05 01 10"],
    "P": ["00 06", "00 30 41 42 33 03"],
    "Q": ["10 30 41 45 36 16 05 01 10", "24 46"],
    "R": ["00 06", "00 30 41 42 33 03", "23 46"],
    "S": ["41 30 10 01 02 13 33 44 45 36 16 05"],
    "T": ["00 40", "20 26"],
    "U": ["00 05 16 36 45 40"],
    "V": ["00 26 40"],
    "W": ["00 16 23 36 40"],
    "X": ["00 46", "40 06"],
    "Y": ["00 23 40", "23 26"],
    "Z": ["00 40 06 46"],
    "0": ["10 30 41 45 36 16 05 01 10", "04 42"],
    "1": ["11 20", "20 26", "06 46"],
    "2": ["01 10 30 41 43 06 46"],
    "3": ["00 30 41 42 33", "33 44 45 36 06"],
    "4": ["00 03 43", "30 36"],
    "5": ["40 00 03 33 44 45 36 06"],
    "6": ["40 30 10 01 06 16 36 45 44 33 03"],
    "7": ["00 40 26"],
    "8": ["10 30 41 42 33 13 02 01 10", "13 33 44 45 36 16 05 04 13"],
    "9": ["10 30 41 42 33 13 02 01 10", "40 46"],
    ".": ["26 26"],
    ",": ["25 26 15"],
    ":": ["22 22", "25 25"],
    "-": ["03 43"],
    "'": ["12 22"],
    "!": ["20 24", "26 26"],
    "?": ["11 20 30 41 42 33 23", "25 25"],
    "/": ["06 40"],
    "(": ["30 21 25 36"],
    ")": ["10 21 25 16"],
    "%": ["00 01", "45 46", "40 06"],
    "$": ["41 30 10 01 02 13 33 44 45 36 16 05", "20 26"],
    "+": ["20 26", "03 43"],
    "=": ["02 42", "04 44"],
    " ": [],
}


def _parse(poly):
    pts = []
    for tok in poly.split():
        pts.append((int(tok[0]), int(tok[1])))
    return pts


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def dot(self, x, y, color, t):
        r = t // 2
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                self.set(x + dx, y + dy, color)

    def line(self, x0, y0, x1, y1, color, t=2):
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.dot(x0, y0, color, t)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def poly(self, pts, color, t=2, closed=False):
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], color, t)
        if closed and len(pts) > 2:
            self.line(pts[-1][0], pts[-1][1], pts[0][0], pts[0][1], color, t)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            base = (yy * self.w + x) * 3
            self.px[base:base + w * 3] = bytes(color) * w

    def rect_outline(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def circle(self, cx, cy, r, color, t=2):
        import math
        pts = []
        for k in range(49):
            a = 2 * math.pi * k / 48
            pts.append((cx + int(round(r * math.cos(a))),
                        cy + int(round(r * math.sin(a)))))
        self.poly(pts, color, t, closed=True)

    def fill_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            for xx in range(cx - dx, cx + dx + 1):
                self.set(xx, yy, color)


def text_width(text, scale):
    return len(text) * 6 * scale


def draw_text(cv, x, y, text, scale, color, thick=None):
    """Draw text with top-left at (x, y). scale = pixels per grid unit."""
    if thick is None:
        thick = max(2, round(scale * 0.5))
    cx = x
    for ch in text:
        for poly in FONT.get(ch, []):
            pts = _parse(poly)
            pts = [(cx + px * scale, y + py * scale) for px, py in pts]
            cv.poly(pts, color, thick)
        cx += 6 * scale
    return cx


def wrap_text(text, scale, max_w):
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


def draw_text_block(cv, x, y, text, scale, color, max_w, line_gap=4, thick=None):
    lines = wrap_text(text, scale, max_w)
    lh = 7 * scale + line_gap
    for i, ln in enumerate(lines):
        draw_text(cv, x, y + i * lh, ln, scale, color, thick)
    return len(lines) * lh


# --- pictograms (simple vector drawings, one per story) ------------------
def pic_clock(cv, x, y, w, h):
    cx, cy, r = x + w // 2, y + h // 2 - 6, 52
    cv.circle(cx, cy, r, INK, 3)
    cv.circle(cx, cy, r - 8, GOLD, 2)
    cv.line(cx, cy, cx, cy - 34, INK, 4)
    cv.line(cx, cy, cx + 26, cy + 10, INK, 4)
    cv.fill_circle(cx, cy, 5, RED)
    # rising chart under the clock
    cv.poly([(x + 8, y + h - 18), (x + 44, y + h - 34),
             (x + 72, y + h - 26), (x + w - 8, y + h - 44)], GREEN, 4)


def pic_strike(cv, x, y, w, h):
    # Gaza City building under an overnight strike: starburst above roof
    bx, by = x + 18, y + 66
    cv.rect(bx, by, 66, h - 84, INK)
    for wy in range(by + 12, by + h - 96, 16):
        cv.rect(bx + 10, wy, 12, 7, GOLD)
        cv.rect(bx + 40, wy, 12, 7, GOLD)
    # starburst over the roof
    sx, sy = x + 110, y + 34
    for dx, dy in [(-26, 0), (26, 0), (0, -26), (0, 26),
                   (-18, -18), (18, -18), (-18, 18), (18, 18)]:
        cv.line(sx, sy, sx + dx, sy + dy, RED, 4)
    cv.fill_circle(sx, sy, 7, ORANGE)


def pic_drone_plant(cv, x, y, w, h):
    # chemical plant: two smokestacks, flame on the hit stack, drone above
    base = y + h - 24
    cv.rect(x + 14, base - 56, 84, 56, NAVY2)
    cv.rect(x + 22, base - 96, 14, 40, INK)
    cv.rect(x + 52, base - 84, 14, 28, INK)
    # flame on the left stack
    fx, fy = x + 29, base - 96
    cv.poly([(fx - 10, fy), (fx - 6, fy - 16), (fx, fy - 6),
             (fx + 6, fy - 18), (fx + 10, fy)], ORANGE, 3)
    # quadcopter drone above the plant
    dx, dy = x + 108, y + 30
    cv.rect(dx - 12, dy - 6, 24, 12, INK)
    cv.line(dx - 20, dy - 12, dx - 4, dy - 12, INK, 3)
    cv.line(dx + 4, dy - 12, dx + 20, dy - 12, INK, 3)
    cv.line(dx - 20, dy + 12, dx - 4, dy + 12, INK, 3)
    cv.line(dx + 4, dy + 12, dx + 20, dy + 12, INK, 3)
    cv.line(dx, dy + 6, dx, dy + 22, RED, 3)
    cv.dot(dx, dy + 26, RED, 3)


def pic_marbles(cv, x, y, w, h):
    # ballot box with marbles dropping into the slot
    base = y + h - 24
    cv.rect(x + 26, base - 62, 78, 62, GREEN)
    cv.rect(x + 26, base - 62, 78, 10, INK)
    cv.rect(x + 52, base - 72, 26, 10, INK)
    # marbles above the box
    cv.fill_circle(x + 46, y + 26, 12, RED)
    cv.fill_circle(x + 78, y + 16, 12, GOLD)
    cv.fill_circle(x + 106, y + 30, 12, NAVY2)
    cv.fill_circle(x + 62, y + 48, 10, TEAL)
    draw_text(cv, x + 35, base - 42, "49.9%", 2, WHITE, thick=2)


def pic_phone_ban(cv, x, y, w, h):
    # phone with "U16" crossed out: under-16 accounts blocked
    px, py = x + 40, y + 14
    cv.rect_outline(px, py, 70, h - 34, INK, 3)
    cv.rect(px + 8, py + 10, 54, 6, INK)
    draw_text(cv, px + 12, py + 30, "U16", 5, NAVY2, thick=3)
    cv.line(px - 6, py + h - 34, px + 76, py + 4, RED, 5)


def pic_hourglass(cv, x, y, w, h):
    # hourglass: the midnight deadline to form a government
    cx, cy = x + w // 2, y + h // 2
    top = [(cx - 34, cy - 52), (cx + 34, cy - 52), (cx, cy)]
    bot = [(cx - 34, cy + 52), (cx + 34, cy + 52), (cx, cy)]
    cv.poly(top, INK, 3, closed=True)
    cv.poly(bot, INK, 3, closed=True)
    # sand piling in the lower bulb
    cv.poly([(cx - 16, cy + 52), (cx + 16, cy + 52), (cx, cy + 18)],
            GOLD, 2)
    cv.line(cx, cy - 46, cx, cy + 12, GOLD, 3)
    # frame rails
    cv.line(cx - 40, cy - 58, cx + 40, cy - 58, INK, 3)
    cv.line(cx - 40, cy + 58, cx + 40, cy + 58, INK, 3)


PICS = [pic_clock, pic_strike, pic_drone_plant, pic_marbles, pic_phone_ban,
        pic_hourglass]

STORIES = [
    ("MARKETS - USA", "WALL STREET GOES 23/5",
     "US STOCKS TRADE 23 HOURS A DAY FROM 9PM ET TONIGHT.", TEAL),
    ("WAR - GAZA", "HAMAS MILITARY CHIEF KILLED",
     "ISRAEL SAYS OVERNIGHT GAZA STRIKE KILLED NAFIZ SOBAIH. HAMAS CONFIRMS.", RED),
    ("WAR - UKRAINE", "DRONES HIT REDKINO PLANT",
     "UKRAINIAN DRONES STRIKE CHEMICAL PLANT IN TVER. FIRE, NO INJURIES.", ORANGE),
    ("AFRICA - GAMBIA", "GAMBIA COUNTS MARBLES",
     "BARROW LEADS WITH 49.9% AS TWO-THIRDS OF VOTES ARE COUNTED.", GREEN),
    ("TECH - AUSTRALIA", "META CUTS 1.5M TEEN ACCOUNTS",
     "YEAR-ONE TALLY OF AUSTRALIA'S UNDER-16 SOCIAL MEDIA BAN.", NAVY2),
    ("POLITICS - ISRAEL", "EISENKOT'S MIDNIGHT DEADLINE",
     "EX-GENERAL MUST TELL PRESIDENT HE HAS A GOVERNMENT OR ASK FOR MORE TIME.", INK),
]


def _chunk(kind, data):
    c = struct.pack(">I", len(data)) + kind + data
    return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


def draw_panel(cv, x, y, w, h, kicker, headline, sub, accent, pic):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 10, accent)
    cv.rect_outline(x, y, w, h, INK, 2)
    # kicker
    draw_text(cv, x + 16, y + 22, kicker, 2, accent, thick=2)
    # pictogram on the left
    pic(cv, x + 10, y + 52, 150, h - 66)
    # headline + sub on the right
    tx = x + 168
    tw = w - 184
    draw_text_block(cv, tx, y + 54, headline, 3, INK, tw, line_gap=5, thick=2)
    n = len(wrap_text(headline, 3, tw))
    draw_text_block(cv, tx, y + 54 + n * (7 * 3 + 5) + 12, sub, 2,
                    DARKGREY, tw, line_gap=5, thick=2)


def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    cv.rect(28, 28, 968, 118, INK)
    cv.rect(28, 28, 968, 6, GOLD)
    title = "THE WORLD IN ONE DAY"
    tw = text_width(title, 7)
    draw_text(cv, 28 + (968 - tw) // 2, 28 + 34, title, 7, WHITE, thick=3)
    # date line
    date = "SUNDAY 6 DECEMBER 2026"
    dw = text_width(date, 5)
    draw_text(cv, (W - dw) // 2, 164, date, 5, RED, thick=3)
    tag = "SIX STORIES THAT DEFINED THE DAY - AS REPORTED"
    tgw = text_width(tag, 2)
    draw_text(cv, (W - tgw) // 2, 214, tag, 2, GREY, thick=2)
    # story grid: 2 cols x 3 rows
    pw, ph, gx, gy = 472, 228, 24, 14
    for i, (kicker, headline, sub, accent, pic) in enumerate(
            zip([s[0] for s in STORIES], [s[1] for s in STORIES],
                [s[2] for s in STORIES], [s[3] for s in STORIES], PICS)):
        col, row = i % 2, i // 2
        draw_panel(cv, 28 + col * (pw + gx), 238 + row * (ph + gy),
                   pw, ph, kicker, headline, sub, accent, pic)
    # footer
    foot = "6 DECEMBER 2026 - THE DAY IN SIX STORIES"
    fw = text_width(foot, 2)
    draw_text(cv, (W - fw) // 2, 968, foot, 2, GREY, thick=2)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") else "./output"
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (os.path.join(out_dir, "entry.png"),
                                   len(data)))


if __name__ == "__main__":
    main()
