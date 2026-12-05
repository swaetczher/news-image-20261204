#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Friday 4 December 2026.

One-page illustrated broadsheet: 13 drawn hero panels + 20 more stories,
a pinned world map, a UTC timeline, a stat bar, a DATE CHECK box and a
badge legend. Drawn with the Python standard library only (zlib, struct,
binascii, math, os). No network, no files read, no randomness, no clock:
two runs write byte-identical PNGs.

News day: events that happened, or were first reported, on Friday
4 December 2026, in any time zone. Every figure comes from a named
source recorded in the data tables below; every story carries a
confidence badge (OFFICIAL / CONFIRMED / REPORTED / CLAIM).

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py   ->  out/entry.png
"""

import binascii
import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (242, 239, 231)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
RED = (199, 50, 46)
BLUE = (29, 78, 137)
GREEN = (46, 125, 50)
AMBER = (183, 121, 31)
HAIR = (200, 194, 176)
WHITE = (255, 255, 255)
PANEL = (251, 250, 246)
SKY = (174, 205, 226)
SEA = (214, 228, 238)
LAND = (226, 214, 178)

# ---------------------------------------------------------------- font 5x7
# Each glyph: 7 rows of 5 bits, "#" = on. Uppercase only; input is upper-cased.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "·": ("00000", "00000", "01100", "01100", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}


def text_w(s, scale):
    return len(s) * (5 * scale + 1) - 1


def draw_text(c, x, y, s, scale=1, color=INK, bold=False):
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT["?"])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == "1":
                    c.rect(cx + col * scale, y + r * scale, scale, scale, color)
                    if bold:
                        c.rect(cx + col * scale + 1, y + r * scale, scale, scale, color)
        cx += 5 * scale + 1
    return cx


def draw_text_centered(c, cx, y, s, scale=1, color=INK, bold=False):
    draw_text(c, cx - text_w(s, scale) // 2, y, s, scale, color, bold)


def wrap_text(s, max_chars):
    """Greedy word wrap; returns list of lines, each <= max_chars chars."""
    words = s.split()
    lines, cur = [], ""
    for wd in words:
        if not cur:
            cur = wd
        elif len(cur) + 1 + len(wd) <= max_chars:
            cur += " " + wd
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg=PAPER):
        self.w, self.h = w, h
        self.buf = bytearray(bg) * (w * h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = color
                i += 3

    def outline(self, x, y, w, h, color, t=1):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1:
                    self.set(xx, yy, color)

    def ellipse_top(self, cx, base_y, rx, ry, color):
        for yy in range(base_y - ry, base_y + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - base_y) / ry) ** 2 <= 1:
                    self.set(xx, yy, color)

    def polygon(self, pts, color):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(math.ceil(xs[k])), int(xs[k + 1]) + 1):
                    self.set(x, y, color)

    def wedge(self, cx, cy, r0, r1, a0, a1, color):
        a0r, a1r = math.radians(a0), math.radians(a1)
        for yy in range(cy - r1, cy + r1 + 1):
            for xx in range(cx - r1, cx + r1 + 1):
                d = math.hypot(xx - cx, yy - cy)
                if r0 <= d <= r1:
                    a = math.atan2(-(yy - cy), xx - cx)
                    if a < 0:
                        a += 2 * math.pi
                    lo, hi = a0r % (2 * math.pi), a1r % (2 * math.pi)
                    inside = (lo <= a <= hi) if lo <= hi else (a >= lo or a <= hi)
                    if inside:
                        self.set(xx, yy, color)

    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.buf[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(typ, data):
            c = struct.pack(">I", len(data)) + typ + data
            return c + struct.pack(">I", binascii.crc32(typ + data) & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- badges
BADGE_COLORS = {"OFFICIAL": GREEN, "CONFIRMED": BLUE,
                "REPORTED": AMBER, "CLAIM": RED}


def draw_badge(c, x, y, text, scale=1):
    w = text_w(text, scale) + 8
    h = 7 * scale + 6
    c.rect(x, y, w, h, BADGE_COLORS[text])
    draw_text(c, x + 4, y + 3, text, scale, WHITE, bold=True)
    return w


def draw_pin_number(c, cx, cy, n, r=11, bg=RED, fg=WHITE, scale=1):
    c.circle(cx, cy, r, bg)
    c.circle(cx, cy, r, bg)
    s = str(n)
    draw_text(c, cx - text_w(s, scale) // 2, cy - 3 * scale, s, scale, fg, bold=True)


# ---------------------------------------------------------------- scenes
# Every scene draws inside box (x, y, w, h). Flat shapes, thick lines,
# at most 4 colours per scene, readable at half size.

def scene_bars_down(c, x, y, w, h):
    c.rect(x, y, w, h, (233, 226, 205))
    base = y + h - 8
    vals = [0.95, 0.8, 0.88, 0.55, 0.42]
    bw = w // 6
    for i, v in enumerate(vals):
        bh = int((h - 18) * v)
        col = GREEN if i < 3 else RED
        c.rect(x + 6 + i * bw, base - bh, bw - 4, bh, col)
    c.line(x + 2, base, x + w - 2, base, INK, 2)
    c.line(x + w - 8, y + 6, x + w - 2, y + 12, RED, 2)
    c.line(x + w - 2, y + 12, x + w - 8, y + 18, RED, 2)
    draw_text(c, x + 34, y + 2, "-6,000", 1, RED, bold=True)


def scene_flame_building(c, x, y, w, h):
    c.rect(x, y, w, h, (232, 222, 208))
    bx, bw = x + w // 4, w // 2
    c.rect(bx, y + h // 2, bw, h // 2, (120, 120, 118))
    c.rect(bx - 6, y + h // 2 - 6, bw + 12, 6, INK)
    for i in range(3):
        c.rect(bx + 8 + i * (bw // 3), y + h // 2 + 8, bw // 5, h // 5, (250, 230, 150))
    fx = x + w // 2
    c.polygon([(fx - 16, y + h // 2), (fx - 6, y + 8), (fx + 2, y + h // 3),
               (fx + 10, y + 4), (fx + 16, y + h // 2)], (232, 110, 30))
    c.polygon([(fx - 8, y + h // 2), (fx - 2, y + h // 4), (fx + 8, y + h // 2)],
              (250, 200, 60))
    draw_text(c, x + 4, y + h - 10, "NO LEAK", 1, RED, bold=True)


def scene_soldiers_flag(c, x, y, w, h):
    c.rect(x, y, w, h, SKY)
    c.rect(x, y + h - 14, w, 14, (196, 178, 138))
    for i, px in enumerate((w // 4, w // 2, 3 * w // 4)):
        c.circle(x + px, y + h - 34, 6, (40, 40, 40))
        c.polygon([(x + px - 7, y + h - 28), (x + px + 7, y + h - 28),
                   (x + px + 4, y + h - 14), (x + px - 4, y + h - 14)],
                  (40, 40, 40) if i != 1 else NAVY)
    c.rect(x + w - 34, y + 6, 3, h // 2, INK)
    c.rect(x + w - 33, y + 6, 26, 9, GREEN)
    c.rect(x + w - 33, y + 15, 26, 9, WHITE)
    c.rect(x + w - 33, y + 24, 26, 9, RED)


def scene_ship_mine(c, x, y, w, h):
    c.rect(x, y, w, h, SKY)
    c.rect(x, y + h - 20, w, 20, (52, 110, 160))
    for i in range(3):
        c.line(x + 4 + i * 14, y + h - 12, x + 12 + i * 14, y + h - 6, WHITE, 2)
    c.polygon([(x + 8, y + h - 34), (x + w - 8, y + h - 34),
               (x + w - 16, y + h - 20), (x + 16, y + h - 20)], (150, 40, 35))
    c.rect(x + w // 3, y + h - 52, w // 3, 18, NAVY)
    c.rect(x + w // 3 + 4, y + h - 62, 4, 10, INK)
    mx, my = x + w - 22, y + 14
    c.circle(mx, my, 7, INK)
    for a in range(0, 360, 45):
        r = math.radians(a)
        c.line(mx, my, mx + int(11 * math.cos(r)), my + int(11 * math.sin(r)), INK, 2)
    draw_text(c, x + 30, y + 2, "3 TANKERS?", 1, RED, bold=True)


def scene_two_flags_doc(c, x, y, w, h):
    c.rect(x, y, w, h, PANEL)
    c.rect(x + 6, y + 6, w // 3, h - 18, WHITE)
    c.outline(x + 6, y + 6, w // 3, h - 18, INK, 1)
    for i in range(4):
        c.rect(x + 11, y + 12 + i * 7, w // 3 - 10, 3, HAIR)
    c.line(x + 10, y + 10, x + w // 3, y + h - 16, RED, 3)
    c.line(x + w // 3, y + 10, x + 10, y + h - 16, RED, 3)
    fx = x + w // 2
    c.rect(fx, y + 8, 4, h - 20, INK)
    c.rect(fx + 4, y + 8, 34, 12, NAVY)
    c.rect(fx + 4, y + 20, 34, 12, WHITE)
    c.rect(fx + 4, y + 32, 34, 12, RED)
    c.rect(fx + 46, y + 8, 4, h - 20, INK)
    c.rect(fx + 50, y + 8, 34, 36, (30, 90, 170))
    c.rect(fx + 50, y + 8, 12, 36, WHITE)
    c.rect(fx + 72, y + 8, 12, 36, RED)
    draw_text(c, x + 6, y + h - 11, "FAKE", 1, RED, bold=True)


def scene_ballot(c, x, y, w, h, big="260"):
    c.rect(x, y, w, h, (233, 226, 205))
    c.rect(x + w // 2 - 22, y + h - 26, 44, 22, NAVY)
    c.rect(x + w // 2 - 28, y + h - 32, 56, 6, INK)
    c.polygon([(x + w // 2 - 14, y + 8), (x + w // 2 + 2, y + 8),
               (x + w // 2 - 2, y + 22), (x + w // 2 - 18, y + 22)], WHITE)
    c.outline(x + w // 2 - 14, y + 8, 16, 14, INK, 1)
    c.line(x + w // 2 - 11, y + 15, x + w // 2 - 6, y + 20, GREEN, 2)
    c.line(x + w // 2 - 6, y + 20, x + w // 2 + 1, y + 10, GREEN, 2)
    draw_text(c, x + 34, y + 2, big, 2, NAVY, bold=True)


def scene_court(c, x, y, w, h, roof=RED):
    c.rect(x, y, w, h, (233, 226, 205))
    c.rect(x + 8, y + h - 12, w - 16, 6, INK)
    c.rect(x + 14, y + h - 18, w - 28, 6, (160, 150, 130))
    for i in range(4):
        px = x + 18 + i * ((w - 36) // 3)
        c.rect(px, y + 16, 8, h - 34, WHITE)
    c.rect(x + 10, y + 10, w - 20, 8, NAVY)
    c.polygon([(x + 6, y + 10), (x + w // 2, y - 2), (x + w - 6, y + 10)], roof)
    c.rect(x + w // 2 - 10, y + h - 30, 20, 12, (90, 60, 30))


def scene_monument(c, x, y, w, h):
    c.rect(x, y, w, h, SKY)
    c.rect(x, y + h - 12, w, 12, (196, 178, 138))
    c.polygon([(x + w // 2 - 16, y + h - 12), (x + w // 2 - 10, y + 10),
               (x + w // 2 + 10, y + 10), (x + w // 2 + 16, y + h - 12)],
              (200, 190, 160))
    c.rect(x + w // 2 - 20, y + h - 18, 40, 6, INK)
    c.rect(x + 8, y + 6, 3, h // 2, INK)
    c.rect(x + 11, y + 6, 26, 8, BLUE)
    c.rect(x + 11, y + 14, 26, 8, WHITE)
    c.rect(x + 11, y + 22, 26, 8, RED)


def scene_sun_heat(c, x, y, w, h):
    c.rect(x, y, w, h, (250, 226, 180))
    cx, cy = x + w // 3, y + h // 2
    c.circle(cx, cy, 16, (240, 130, 30))
    for a in range(0, 360, 30):
        r = math.radians(a)
        c.line(cx + int(19 * math.cos(r)), cy + int(19 * math.sin(r)),
               cx + int(26 * math.cos(r)), cy + int(26 * math.sin(r)),
               (240, 130, 30), 2)
    tx = x + 2 * w // 3
    c.rect(tx, y + 8, 10, h - 16, WHITE)
    c.outline(tx, y + 8, 10, h - 16, INK, 1)
    c.rect(tx + 2, y + 10, 6, int((h - 20) * 0.8), RED)
    c.circle(tx + 5, y + h - 12, 8, RED)
    draw_text(c, x + 4, y + h - 10, "40C+", 1, RED, bold=True)


def scene_chip(c, x, y, w, h):
    c.rect(x, y, w, h, (220, 228, 238))
    cx, cy = x + w // 2, y + h // 2
    for i in range(3):
        c.line(cx - 22, y + 10 + i * 12, cx - 10, y + 10 + i * 12, INK, 2)
        c.line(cx + 10, y + 10 + i * 12, cx + 22, y + 10 + i * 12, INK, 2)
    c.rect(cx - 16, cy - 14, 32, 28, NAVY)
    c.rect(cx - 9, cy - 7, 18, 14, (60, 160, 110))
    draw_text(c, cx - 9, cy - 5, "AI", 1, WHITE, bold=True)
    draw_text(c, cx - 18, y + 2, "SENATE", 1, NAVY, bold=True)


def scene_trophy(c, x, y, w, h):
    c.rect(x, y, w, h, (233, 226, 205))
    cx = x + w // 2
    c.polygon([(cx - 14, y + 8), (cx + 14, y + 8), (cx + 8, y + 30),
               (cx - 8, y + 30)], (212, 175, 55))
    c.rect(cx - 3, y + 30, 6, 8, (212, 175, 55))
    c.rect(cx - 12, y + 38, 24, 5, INK)
    c.line(cx - 14, y + 12, cx - 24, y + 20, (212, 175, 55), 3)
    c.line(cx + 14, y + 12, cx + 24, y + 20, (212, 175, 55), 3)
    c.ellipse(cx, y + h - 8, w // 2 - 6, 6, GREEN)
    draw_text(c, x + 30, y + 2, "34-33", 2, NAVY, bold=True)


def scene_skyline_flag(c, x, y, w, h):
    c.rect(x, y, w, h, SKY)
    heights = [0.5, 0.8, 0.6, 0.9, 0.55]
    bw = w // 5
    for i, v in enumerate(heights):
        bh = int((h - 14) * v)
        c.rect(x + i * bw + 2, y + h - 14 - bh, bw - 4, bh, (120, 120, 118))
    c.rect(x, y + h - 14, w, 14, (196, 178, 138))
    c.rect(x + w - 30, y + 6, 3, h // 2, INK)
    c.rect(x + w - 29, y + 6, 24, 8, (0, 120, 80))
    c.rect(x + w - 29, y + 14, 24, 8, WHITE)
    c.rect(x + w - 29, y + 22, 24, 8, RED)
    draw_text(c, x + 4, y + 2, "BEIRUT", 1, NAVY, bold=True)


SCENES = {
    "bars": scene_bars_down, "flame": scene_flame_building,
    "soldiers": scene_soldiers_flag, "ship": scene_ship_mine,
    "flags": scene_two_flags_doc, "ballot": scene_ballot,
    "ballot81": lambda c, x, y, w, h: scene_ballot(c, x, y, w, h, "81-25"),
    "court": scene_court, "court2": lambda c, x, y, w, h: scene_court(c, x, y, w, h, NAVY),
    "monument": scene_monument,
    "sun": scene_sun_heat, "chip": scene_chip,
    "trophy": scene_trophy, "skyline": scene_skyline_flag,
}


# ---------------------------------------------------------------- world map
# Rough continent polygons in lon/lat, equirectangular projection.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-75, 58), (-65, 60), (-55, 52), (-60, 47), (-70, 42),
     (-75, 35), (-80, 26), (-85, 30), (-90, 21), (-95, 19), (-105, 20),
     (-110, 23), (-115, 30), (-125, 40), (-125, 49), (-135, 58),
     (-150, 60), (-165, 60), (-168, 66)],
    [(-80, 10), (-75, 8), (-70, 11), (-62, 9), (-55, 5), (-50, 0),
     (-40, -5), (-35, -8), (-40, -20), (-48, -28), (-55, -35), (-60, -38),
     (-65, -45), (-70, -52), (-73, -40), (-72, -30), (-70, -20),
     (-78, -8), (-80, 0), (-80, 10)],
    [(-10, 36), (-2, 37), (3, 38), (10, 37), (15, 40), (20, 40),
     (23, 36), (28, 41), (30, 36), (36, 36), (30, 31), (22, 33),
     (10, 34), (0, 36), (-10, 36)],
    [(-18, 33), (-15, 27), (-10, 30), (-5, 35), (10, 37), (20, 32),
     (30, 31), (35, 28), (40, 20), (43, 12), (50, 11), (55, 17),
     (58, 24), (50, 30), (44, 30), (35, 29), (30, 32), (20, 32),
     (10, 34), (0, 36), (-10, 29), (-17, 20), (-17, 15), (-12, 8),
     (-8, 5), (-13, 0), (-8, -5), (0, -10), (9, -12), (13, -18),
     (18, -25), (25, -33), (32, -28), (40, -15), (40, -5), (35, 0),
     (30, -2), (20, -5), (12, -8), (8, -2), (0, 0), (-8, 4), (-15, 10),
     (-18, 15), (-18, 33)],
    [(-10, 44), (0, 46), (5, 50), (10, 55), (18, 56), (20, 60),
     (30, 60), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73),
     (100, 75), (120, 73), (140, 72), (160, 70), (178, 66), (178, 62),
     (160, 60), (150, 59), (140, 55), (130, 45), (127, 40), (122, 38),
     (115, 30), (110, 20), (105, 10), (100, 8), (95, 15), (90, 22),
     (85, 20), (80, 15), (77, 8), (73, 20), (68, 25), (62, 25),
     (58, 26), (52, 28), (48, 30), (44, 29), (40, 25), (35, 30),
     (30, 36), (25, 40), (20, 45), (15, 44), (10, 44), (5, 43),
     (0, 40), (-5, 36), (-10, 44)],
    [(113, -22), (120, -20), (130, -12), (135, -12), (142, -11),
     (150, -22), (153, -27), (150, -37), (140, -38), (130, -32),
     (120, -34), (115, -32), (113, -22)],
    [(130, 31), (135, 34), (140, 37), (141, 42), (140, 45),
     (135, 43), (132, 35), (130, 31)],
    [(95, -5), (100, -2), (105, -5), (110, -7), (115, -8), (120, -10),
     (125, -9), (130, -5), (135, -3), (140, -5), (138, -8), (130, -8),
     (120, -10), (110, -8), (100, -5), (95, -5)],
]


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y):
            xi = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
            if x < xi:
                inside = not inside
    return inside


def draw_world_map(c, x, y, w, h, pins):
    """pins: list of (lon, lat, number). Returns nothing; draws sea, land
    dots, graticule and numbered pins."""
    c.rect(x, y, w, h, SEA)
    for gx in range(-180, 181, 30):
        px = x + int((gx + 180) / 360 * w)
        c.line(px, y, px, y + h, (190, 205, 215), 1)
    for gy in (-60, -30, 0, 30, 60):
        py = y + int((90 - gy) / 180 * h)
        c.line(x, py, x + w, py, (190, 205, 215), 1)
    step = 6
    for gy in range(y + 3, y + h - 2, step):
        lat = 90 - (gy - y) / h * 180
        for gx in range(x + 3, x + w - 2, step):
            lon = (gx - x) / w * 360 - 180
            if any(point_in_poly(lon, lat, poly) for poly in CONTINENTS):
                c.circle(gx, gy, 2, (198, 182, 138))
    drawn = []
    for lon, lat, num in pins:
        px = x + int((lon + 180) / 360 * w)
        py = y + int((90 - lat) / 180 * h)
        ox, oy = 0, 0
        for dx, dy, _ in drawn:
            if abs(px + ox - dx) < 24 and abs(py + oy - dy) < 22:
                for cand in ((0, -20), (0, 20), (-22, 0), (22, 0),
                             (0, -38), (-22, -20), (22, -20)):
                    nx, ny = px + cand[0], py + cand[1]
                    if all(abs(nx - ex) >= 24 or abs(ny - ey) >= 22
                           for ex, ey, _ in drawn):
                        ox, oy = cand
                        break
                else:
                    ox, oy = 0, -38
        drawn.append((px + ox, py + oy, num))
        if ox or oy:
            c.line(px, py, px + ox, py + oy, RED, 1)
        draw_pin_number(c, px + ox, py + oy, num,
                        r=10, bg=RED if num == 1 else NAVY)


# ---------------------------------------------------------------- the news
# Badge rules: OFFICIAL = an authority's own word/figures; CONFIRMED = 2+
# independent outlets; REPORTED = one outlet or witnesses; CLAIM = one
# side's claim, unverified. In doubt the lower badge is used.
# lon/lat are approximate, for the map pins only.
HEROES = [
    dict(n=1, kicker="USA - JOBS", scene="bars", lon=-77.0, lat=38.9,
         headline="US ECONOMY SHEDS 6,000 JOBS",
         dek="PAYROLLS -6,000 IN NOV; RATE 4.0%.",
         badge="OFFICIAL", src="BLS - BBC - AL JAZEERA"),
    dict(n=2, kicker="RUSSIA - BLAST", scene="flame", lon=43.4, lat=54.9,
         headline="SAROV: 5 DEAD",
         dek="NO RADIATION LEAK",
         badge="OFFICIAL", src="REUTERS - BBC"),
    dict(n=3, kicker="GAZA - FORCE", scene="soldiers", lon=34.5, lat=31.5,
         headline="500 TROOPS FOR GAZA",
         dek="RAFAH PILOT FIRST",
         badge="CONFIRMED", src="AL JAZEERA - AP"),
    dict(n=4, kicker="HORMUZ - CLAIM", scene="ship", lon=56.5, lat=26.6,
         headline="3 TANKERS HIT",
         dek="CLAIM UNVERIFIED",
         badge="CLAIM", src="REUTERS - OPEN CHRONICLE"),
    dict(n=5, kicker="EUROPE - FAKE", scene="flags", lon=-0.1, lat=51.5,
         headline="KREMLIN'S FAKE CALL",
         dek="LONDON, PARIS: BOGUS",
         badge="CONFIRMED", src="POLITICO - ELYSEE - UK GOVT"),
    dict(n=6, kicker="USA - HOUSE", scene="ballot", lon=-93.5, lat=45.0,
         headline="DEMS WIN 260TH SEAT",
         dek="FLIPS MINNESOTA 1ST",
         badge="CONFIRMED", src="AP - REUTERS"),
    dict(n=7, kicker="KOREA - COURT", scene="court", lon=127.0, lat=37.5,
         headline="YOON TERM CUT TO 23",
         dek="ONE OFFENCE, NOT TWO",
         badge="CONFIRMED", src="AL JAZEERA - YONHAP"),
    dict(n=8, kicker="PHILIPPINES - TRIAL", scene="court2", lon=121.0, lat=14.6,
         headline="DUTERTE ON STAND",
         dek="FACES $13M QUESTIONS",
         badge="CONFIRMED", src="AL JAZEERA"),
    dict(n=9, kicker="PNG - VOTE", scene="ballot81", lon=147.1, lat=-9.5,
         headline="PNG VOTES NO, 81-25",
         dek="97.7% YES IN 2019",
         badge="OFFICIAL", src="RNZ - PNG PARLIAMENT"),
    dict(n=10, kicker="FRANCE - RETURN", scene="monument", lon=2.35, lat=48.85,
         headline="HOME AFTER 134 YEARS",
         dek="KALI'NA AND ARAWAK RETURN",
         badge="CONFIRMED", src="AL JAZEERA - FRANCE 24"),
    dict(n=11, kicker="CLIMATE - HEAT", scene="sun", lon=151.2, lat=-33.9,
         headline="EL NINO RECORD",
         dek="STRONGEST SINCE 1950",
         badge="OFFICIAL", src="WMO - SPYGLASS"),
    dict(n=12, kicker="USA - TECH", scene="chip", lon=-112.0, lat=33.4,
         headline="TRUMP: NO CRIME",
         dek="NOTHING CRIMINAL",
         badge="CONFIRMED", src="BBC - AL JAZEERA"),
    dict(n=13, kicker="SPORT - TITLE", scene="trophy", lon=-97.1, lat=32.7,
         headline="UTAH WINS 34-33",
         dek="TD WITH 2 SECONDS LEFT",
         badge="CONFIRMED", src="FOOTIPEDIA - ESPN"),
]

ALSO = [
    "Yemen: navy chief killed (AP)",
    "Iran: sanctions praised (Hill)",
    "Russia: bases grow (Reuters)",
    "Poland warns NATO air gaps (Reuters)",
    "Senegal: TikTok pulls posts (Reuters)",
    "Haiti: troops secure base (Reuters)",
    "Canada: Carney climate plan (WSJ)",
    "IMO: ship carbon price off (Reuters)",
    "US: judge frees student (Politico)",
    "US: ICE arrests LA rafter (NYT)",
    "US: Waltz named press secretary (AP)",
    "US: 63 pardons, incl. Holiday (AP)",
    "Kyiv: 68,104 losses (Al Jazeera)",
    "US: MAGA Inc spent $471M (NYT)",
    "US: AG drops death defence (NYT)",
    "US: judge blocks trans ban (NYT)",
    "Iraq: Sadr fills Tahrir (Al Jazeera)",
    "Myanmar: protests hit ICJ ruling (AFP)",
    "UK: 3 charged over plant bid (AP)",
    "NBA: Wemby scores 40 (Footipedia)",
]

STATS = [
    ("-6,000", "US JOBS IN NOV"),
    ("5", "DEAD AT SAROV"),
    ("260", "DEM HOUSE SEATS"),
    ("500", "TROOPS FOR GAZA"),
    ("40C+", "AUSTRALIA HEAT"),
    ("81-25", "PNG VOTE"),
]

TIMELINE = [
    ("13:30", "JOBS -6,000"),
    ("18:55", "SAROV 5 DEAD"),
    ("21:42", "EISENKOT"),
    ("23:34", "UN: NUKES"),
]

DATE_CHECK = ("Dec 3: Senate grills Huang; Chiefs beat Rams 17-10; Spurs 1-1 "
              "Fulham - Dec 5: China tunnel fire kills 26; Gambia votes - "
              "Dec 6: Eisenkot deadline - Dec 8-9: Fed meets")

TOTAL = len(HEROES) + len(ALSO)
REGIONS = 13


# ---------------------------------------------------------------- layout
MX = 24
CW = 1024 - 2 * MX


def draw_topbar(c):
    c.rect(0, 0, 1024, 20, NAVY)
    draw_text_centered(
        c, 512, 6,
        "THE WORLD IN ONE DAY - 33 STORIES - 13 REGIONS - 13 DRAWN SCENES "
        "- ALL HAPPENED OR FIRST REPORTED FRIDAY 4 DECEMBER 2026",
        1, WHITE, bold=True)


def draw_masthead(c):
    draw_text_centered(c, 512, 24, "THE WORLD IN ONE DAY", 5, INK, bold=True)
    draw_text_centered(c, 512, 62, "FRIDAY, 4 DECEMBER 2026", 3, RED, bold=True)
    draw_text_centered(
        c, 512, 84, "US JOBS FALL - SAROV BLAST KILLS 5 - GAZA FORCE READIES",
        1, INK)
    c.line(MX, 94, 1024 - MX, 94, HAIR, 1)


def draw_timeline(c):
    c.rect(MX, 96, CW, 22, (232, 226, 205))
    parts = ["UTC"] + ["%s %s" % (t, e) for t, e in TIMELINE]
    txt = " - ".join(parts)
    draw_text(c, MX + 6, 102, txt, 2, NAVY, bold=True)


def draw_hero_panel(c, x, y, w, h, hero, scene_h, headline_scale,
                    dek_lines, show_dek=True):
    c.rect(x, y, w, h, PANEL)
    c.outline(x, y, w, h, HAIR, 1)
    SCENES[hero["scene"]](c, x + 1, y + 1, w - 2, scene_h)
    draw_pin_number(c, x + 14, y + 14, hero["n"], r=10,
                    bg=RED if hero["n"] == 1 else NAVY)
    bw = draw_badge(c, x + w - 4 - (text_w(hero["badge"], 1) + 8), y + 4,
                    hero["badge"], 1)
    ky = y + scene_h + 5
    draw_text(c, x + 8, ky, hero["kicker"], 1, RED, bold=True)
    inner = w - 16
    adv = 5 * headline_scale + 1
    maxch = inner // adv
    lines = wrap_text(hero["headline"], maxch)[:2]
    hy = ky + 10
    for ln in lines:
        draw_text(c, x + 8, hy, ln, headline_scale, INK, bold=True)
        hy += 7 * headline_scale + 2
    if show_dek:
        dmax = inner // (5 * 2 + 1)
        dlines = wrap_text(hero["dek"], dmax)[:dek_lines]
        dy = hy + 2
        for ln in dlines:
            draw_text(c, x + 8, dy, ln, 2, INK)
            dy += 15
    draw_text(c, x + 8, y + h - 11, hero["src"], 1, (90, 84, 70))


def draw_hero1(c, hero):
    x, y, w, h = MX, 118, 596, 212
    draw_hero_panel(c, x, y, w, h, hero, 90, 5, 1)


def draw_map_panel(c, heroes):
    x, y, w, h = 628, 118, 372, 212
    c.rect(x, y, w, h, PANEL)
    c.outline(x, y, w, h, HAIR, 1)
    draw_text(c, x + 8, y + 6, "WHERE IT HAPPENED", 2, NAVY, bold=True)
    pins = [(hh["lon"], hh["lat"], hh["n"]) for hh in heroes]
    draw_world_map(c, x + 8, y + 24, w - 16, 128, pins)
    places = ["1 WASHINGTON", "2 SAROV", "3 GAZA", "4 HORMUZ", "5 LONDON",
              "6 MINNESOTA", "7 SEOUL", "8 MANILA", "9 PORT MORESBY",
              "10 PARIS", "11 SYDNEY", "12 ARIZONA", "13 ARLINGTON"]
    colw = (w - 16) // 2
    for i, p in enumerate(places):
        cx = x + 8 + (i % 2) * colw
        cy = y + 156 + (i // 2) * 8
        draw_text(c, cx, cy, p, 1, INK)


def draw_statbar(c):
    y, h = 724, 48
    c.line(MX, y, 1024 - MX, y, HAIR, 1)
    c.line(MX, y + h, 1024 - MX, y + h, HAIR, 1)
    cell = CW // len(STATS)
    for i, (num, label) in enumerate(STATS):
        cx = MX + i * cell + cell // 2
        draw_text_centered(c, cx, y + 6, num, 4, NAVY, bold=True)
        draw_text_centered(c, cx, y + 36, label, 1, INK)
        if i:
            c.line(MX + i * cell, y + 6, MX + i * cell, y + h - 6, HAIR, 1)


def draw_also(c):
    y, h = 772, 172
    c.rect(MX, y, CW, 22, NAVY)
    draw_text(c, MX + 8, y + 7,
              "ALSO ON FRIDAY 4 DECEMBER - 20 MORE STORIES, EACH WITH ITS SOURCE",
              2, WHITE, bold=True)
    cols, rows = 4, 5
    colw = CW // cols
    rowh = 28
    for idx, item in enumerate(ALSO):
        col, row = idx // rows, idx % rows
        num = 14 + idx
        ix = MX + col * colw + 2
        iy = y + 26 + row * rowh
        lines = wrap_text("%d. %s" % (num, item), 21)[:2]
        dy = iy
        for ln in lines:
            draw_text(c, ix, dy, ln, 2, INK)
            dy += 15


def draw_datecheck(c):
    y, h = 944, 28
    c.rect(MX, y, CW, h, (250, 235, 230))
    c.outline(MX, y, CW, h, RED, 2)
    lx = MX + 6
    lw = text_w("DATE CHECK", 1) + 8
    c.rect(lx, y + 6, lw, 13, RED)
    draw_text(c, lx + 4, y + 9, "DATE CHECK", 1, WHITE, bold=True)
    draw_text(c, lx + lw + 8, y + 9,
              "NOT DEC 4 - DEC 3: HUANG GRILLED; CHIEFS 17-10; SPURS 1-1 - "
              "DEC 5: TUNNEL FIRE 26 DEAD; GAMBIA VOTES - DEC 6: EISENKOT "
              "DEADLINE - DEC 8-9: FED MEETS",
              1, INK, bold=True)


def draw_footer(c):
    y = 972
    x = MX
    for badge, meaning in (("OFFICIAL", "AN AUTHORITY'S WORD"),
                           ("CONFIRMED", "2+ OUTLETS"),
                           ("REPORTED", "ONE OUTLET"),
                           ("CLAIM", "ONE SIDE, UNVERIFIED")):
        w = draw_badge(c, x, y + 4, badge, 1)
        x += w + 4
        w2 = text_w(meaning, 1)
        draw_text(c, x, y + 7, meaning, 1, INK)
        x += w2 + 14
    draw_text(c, MX, y + 26,
              "TIMES ARE UTC - ALL SCENES ARE DRAWN - SOURCES: REUTERS, AP, "
              "BBC, AL JAZEERA, NYT, WSJ, POLITICO, RNZ, WMO, BLS, FEC",
              1, (90, 84, 70))


def build():
    # No silent truncation: every headline must wrap to at most 2 lines,
    # every small-panel dek to at most 1 line, every ALSO ON item to 2.
    assert len(wrap_text(HEROES[0]["headline"], 22)) <= 2
    for hero in HEROES[1:9]:
        assert len(wrap_text(hero["headline"], 10)) <= 2
        assert len(wrap_text(hero["dek"], 20)) <= 1
    for hero in HEROES[9:13]:
        assert len(wrap_text(hero["headline"], 10)) <= 2
    for i, item in enumerate(ALSO):
        assert len(wrap_text("%d. %s" % (14 + i, item), 21)) <= 2
    assert TOTAL == 33 and len(HEROES) == 13 and len(ALSO) == 20
    c = Canvas(W, H, PAPER)
    draw_topbar(c)
    draw_masthead(c)
    draw_timeline(c)
    draw_hero1(c, HEROES[0])
    draw_map_panel(c, HEROES)
    row2 = [(MX, 330), (MX + 244, 330), (MX + 488, 330), (MX + 732, 330)]
    row3 = [(MX, 472), (MX + 244, 472), (MX + 488, 472), (MX + 732, 472)]
    row4 = [(MX, 614), (MX + 244, 614), (MX + 488, 614), (MX + 732, 614)]
    for (x, y), hero in zip(row2, HEROES[1:5]):
        draw_hero_panel(c, x, y, 238, 142, hero, 36, 4, 1)
    for (x, y), hero in zip(row3, HEROES[5:9]):
        draw_hero_panel(c, x, y, 238, 142, hero, 36, 4, 1)
    for (x, y), hero in zip(row4, HEROES[9:13]):
        draw_hero_panel(c, x, y, 238, 110, hero, 22, 4, 0, show_dek=False)
    draw_statbar(c)
    draw_also(c)
    draw_datecheck(c)
    draw_footer(c)
    return c


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    data = build().png_bytes()
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
