#!/usr/bin/env python3
"""Render a one-page newspaper poster summing up world news of 6 Dec 2026.

Stdlib only. No network. Deterministic output: the same input always
produces the same PNG bytes.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (253, 251, 245)
INK = (18, 18, 18)
RED = (178, 28, 28)
BLUE = (30, 58, 95)
GREY = (110, 110, 105)
LIGHT = (232, 228, 218)

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 characters ('#' = ink).
FONT = {
    'A': ("..#..", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'a': (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    'j': (".....", "...#.", ".....", "..##.", "...#.", "...#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ',': (".....", ".....", ".....", ".....", "..##.", "..##.", ".#..."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    ':': (".....", ".....", "..#..", ".....", "..#..", ".....", "....."),
    ';': (".....", ".....", "..#..", ".....", "..#..", ".#...", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.#.#", "#..##"),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '+': (".....", "..#..", "..#..", ".####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    ']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    '|': ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap(text, scale, max_width):
    """Greedy word wrap; returns a list of lines."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def box(self, x, y, w, h, color, thick=1):
        self.hline(x, y, w, color, thick)
        self.hline(x, y + h - thick, w, color, thick)
        self.vline(x, y, h, color, thick)
        self.vline(x + w - thick, y, h, color, thick)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color, thick=2):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - thick) ** 2 <= d <= r * r:
                    self.set(xx, yy, color)

    def half_disc(self, cx, cy, r, color):
        # Left half filled, right half outline only.
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)
        self.ring(cx, cy, r, color, 2)

    def glyph(self, x, y, scale, ch, color, bold=False):
        rows = FONT.get(ch)
        if rows is None:
            rows = FONT['?']
        for ry, row in enumerate(rows):
            for rx, c in enumerate(row):
                if c == '#':
                    for dy in range(scale):
                        for dx in range(scale):
                            self.set(x + rx * scale + dx, y + ry * scale + dy, color)
                            if bold:
                                self.set(x + rx * scale + dx + 1, y + ry * scale + dy, color)

    def text(self, x, y, scale, s, color, bold=False):
        cx = x
        for ch in s:
            self.glyph(cx, y, scale, ch, color, bold)
            cx += 6 * scale
        return cx

    def text_center(self, y, scale, s, color, bold=False, cx=512):
        self.text(cx - text_width(s, scale) // 2, y, scale, s, color, bold)

    def para(self, x, y, scale, s, color, max_width, leading=None):
        if leading is None:
            leading = 9 * scale
        for line in wrap(s, scale, max_width):
            self.text(x, y, scale, line, color)
            y += leading
        return y


# ---------------------------------------------------------------- png
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ---------------------------------------------------------------- poster
def draw_certainty(cv, x, y, kind, label):
    """kind: 'confirmed' | 'reported' | 'developing'."""
    if kind == 'confirmed':
        cv.disc(x + 5, y + 5, 5, RED)
    elif kind == 'reported':
        cv.half_disc(x + 5, y + 5, 5, BLUE)
    else:
        cv.ring(x + 5, y + 5, 5, GREY, 2)
    cv.text(x + 16, y, 1, label, GREY)


def draw_story(cv, x, y, w, kicker, headline, body, cert, cert_label,
               head_scale=3, body_scale=2):
    cv.text(x, y, 2, kicker, RED, bold=True)
    y += 18
    for line in wrap(headline, head_scale, w):
        cv.text(x, y, head_scale, line, INK, bold=True)
        y += 9 * head_scale + 2
    y += 2
    y = cv.para(x, y, body_scale, body, INK, w, leading=15)
    y += 6
    draw_certainty(cv, x, y, cert, cert_label)
    return y + 14


def build():
    cv = Canvas(W, H, PAPER)
    M = 36                      # margin
    CW = W - 2 * M              # content width = 952

    # ---- masthead
    cv.text_center(30, 2, "SUNDAY, 6 DECEMBER 2026", INK, bold=True)
    cv.text_center(56, 6, "THE WORLD IN ONE PAGE", INK, bold=True)
    cv.text_center(108, 2, "THE DAY'S NEWS FROM FIVE CONTINENTS - IN ONE PAGE",
                   GREY)
    cv.hline(M, 138, CW, INK, 3)
    cv.hline(M, 144, CW, INK, 1)

    # ---- lead story
    y = 158
    cv.text(M, y, 2, "LEAD STORY  |  UNITED STATES", RED, bold=True)
    y += 20
    cv.text(M, y, 4, "FIRING SQUAD AT FORT HOOD", INK, bold=True)
    y += 36
    cv.text(M, y, 3, "First U.S. military execution since 1961", BLUE, bold=True)
    y += 30
    y = cv.para(M, y, 2,
                "Former Army Major Nidal Hasan was executed by firing squad "
                "on Saturday at Fort Hood, Texas - the same base where he "
                "killed 13 people in 2009. The U.S. Supreme Court had "
                "refused a final bid to halt the execution.",
                INK, CW, leading=17)
    y += 8
    draw_certainty(cv, M, y, 'confirmed', "CONFIRMED - U.S. ARMY / BBC")
    y += 18
    cv.hline(M, y, CW, INK, 1)

    # ---- the day in numbers
    y += 14
    cv.text(M, y, 2, "THE DAY IN NUMBERS", RED, bold=True)
    y += 22
    stats = [
        ("26", "KILLED IN TUNNEL FIRE, CHINA"),
        ("8", "HOSTAGES KILLED, PAKISTAN MINE"),
        ("6", "CREW KILLED, RED SEA STRIKE"),
        ("600,000", "RUSSIAN TROOPS KILLED, SPY CHIEF"),
    ]
    box_w = (CW - 3 * 12) // 4
    for i, (num, label) in enumerate(stats):
        bx = M + i * (box_w + 12)
        cv.box(bx, y, box_w, 64, INK, 1)
        cv.rect(bx, y, box_w, 4, RED)
        nscale = 5 if len(num) <= 2 else 4
        cv.text_center(y + 10, nscale, num, INK, bold=True, cx=bx + box_w // 2)
        cv.text(bx + 10, y + 46, 1, label, GREY)
    y += 64 + 12
    cv.hline(M, y, CW, INK, 1)

    # ---- two columns, two stories each
    y += 16
    col_w = (CW - 24) // 2
    lx, rx = M, M + col_w + 24
    y1 = draw_story(
        cv, lx, y, col_w,
        "CHINA  |  DISASTER",
        "TUNNEL BLAZE KILLS 26",
        "A truck caught fire inside an expressway tunnel in Fujian "
        "province late on Friday, trapping motorists as the blaze "
        "spread. State media said 26 people were killed.",
        'confirmed', "CONFIRMED - STATE MEDIA")
    y1 = draw_story(
        cv, lx, y1 + 8, col_w,
        "PAKISTAN  |  SECURITY",
        "MINE ATTACK KILLS EIGHT",
        "Gunmen stormed Barrick's Reko Diq mine project in Balochistan, "
        "killing eight hostages, including one Australian and two South "
        "Africans. All seven attackers were killed.",
        'confirmed', "CONFIRMED - GOVERNMENT / SCMP")
    y2 = draw_story(
        cv, rx, y, col_w,
        "MIDDLE EAST  |  CONFLICT",
        "SAUDI COALITION HITS BACK",
        "The Saudi-led coalition said it launched a decisive military "
        "response after Houthi attacks on Saudi territory, as the group "
        "threatened sites in Riyadh. A Red Sea strike killed six crew.",
        'confirmed', "CONFIRMED - COALITION / AP")
    y2 = draw_story(
        cv, rx, y2 + 8, col_w,
        "UKRAINE  |  EUROPE",
        "600,000 RUSSIAN DEAD",
        "Britain's spy chief said more than 600,000 Russian troops have "
        "been killed in Ukraine since Moscow's full-scale invasion "
        "nearly five years ago.",
        'confirmed', "CONFIRMED - PUBLIC STATEMENT")
    y = max(y1, y2) + 6
    cv.hline(M, y, CW, INK, 1)

    # ---- also today: full-width short items, certainty inline
    y += 14
    cv.text(M, y, 2, "ALSO ON 6 DECEMBER", RED, bold=True)
    y += 22
    also = [
        "DOHA - UN chief Guterres said the Strait of Hormuz could reopen "
        "if the U.S. accepts Iran's right to enrich uranium. Democrats "
        "pressed Congress for leverage to curb the war. (CONFIRMED)",
        "SPACE + TECH - Reuters reported China tested a satellite "
        "missile intercept, a first of its kind. OpenAI and Anthropic "
        "warned of flaws in internet cryptography. (REPORTED)",
        "WASHINGTON - The U.S. probes whether friendly fire downed an "
        "F-16 near Iran; the pilot was rescued. Trump named Mike Waltz "
        "press secretary; TSMC broke ground in Arizona. (REPORTED)",
    ]
    for item in also:
        y = cv.para(M, y, 2, item, INK, CW, leading=16)
        y += 6
    cv.hline(M, y, CW, INK, 3)

    # ---- footer: certainty legend + sources
    y += 10
    fx = M
    fx = _legend(cv, fx, y, 'confirmed', "CONFIRMED = officially confirmed")
    fx = _legend(cv, fx + 30, y, 'reported', "REPORTED = reported by named outlets")
    fx = _legend(cv, fx + 30, y, 'developing', "DEVELOPING = still being checked")
    y += 18
    cv.text(M, y, 1,
            "Sources: Associated Press, Reuters, BBC, SCMP, Japan Today. "
            "All events dated Sunday, 6 December 2026.",
            GREY)
    return cv


def _legend(cv, x, y, kind, label):
    if kind == 'confirmed':
        cv.disc(x + 5, y + 5, 5, RED)
    elif kind == 'reported':
        cv.half_disc(x + 5, y + 5, 5, BLUE)
    else:
        cv.ring(x + 5, y + 5, 5, GREY, 2)
    return cv.text(x + 16, y, 1, label, INK)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(here, "output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png)
    print("wrote", os.path.join(out_dir, "entry.png"), len(png), "bytes")


if __name__ == "__main__":
    main()
