#!/usr/bin/env python3
"""news-image-20261128: draw one 1024x1024 newspaper front page that sums up
Saturday 28 November 2026's world news, using only the Python standard
library. Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Deterministic: the same bytes on every run -- no clock, no randomness, no
network, one fixed zlib level, no timestamps in the PNG.

The stories, each verified against reporting dated 28 November 2026
(AP / Reuters via the day's round-ups, plus the day's own wires):
  1. AFGHANISTAN -- an explosives depot beside a middle school in Kunar
     province explodes on Saturday morning: 7 pupils killed, up to 99 hurt;
     officials blame negligence at the depot.
  2. UKRAINE -- Russia says its defences shot down 1,246 Ukrainian drones
     overnight, a record claim; Kyiv proposes a Black Sea ceasefire so food
     exports can flow, and Moscow has not replied.
  3. RIYADH -- Saudi air defences intercept a Houthi cruise missile aimed
     at Riyadh, the third weapon fired at the kingdom in 72 hours.
  4. GAZA -- an Israeli strike kills two Médecins Sans Frontières staff
     outside a clinic in Gaza City; 17 of the charity's staff have now
     been killed in Gaza.
  5. TAIWAN -- voters cast ballots in local elections and a referendum on
     reversing the nuclear-free energy policy, as China sends 33 warplanes
     and 8 warships around the island.
  6. GERMANY -- the Bundestag passes a record 556 billion euro budget for
     2027 by 317 votes to 260, with 210.4 billion euros of new borrowing.
  7. KENYA -- doomsday cult leader Paul Mackenzie is found guilty of the
     manslaughter of 123 followers he told to fast to death in Shakahola.
  8. MARKETS -- Nasdaq +2.31%, S&P 500 +1.60%, gold +3.75%, Brent -3.98%.
  9. ALSO -- Australia's conservatives sweep Victoria, ending 12 years of
     Labor; a Peruvian Air Force helicopter crash kills 8 in the VRAEM;
     Italy beat Czechia 2-1 to reach the Davis Cup final.
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 232)
INK = (20, 20, 20)
RED = (166, 30, 30)
BLUE = (29, 78, 137)
GREY = (110, 104, 90)
RULE = (60, 56, 48)

# ---------------------------------------------------------------------------
# Letterforms. Each glyph is seven rows of five cells; 'X' is ink. Text is
# uppercased before drawing, so only capitals, digits and punctuation are
# needed; anything unlisted draws as a blank five cells wide.
# ---------------------------------------------------------------------------
# Each glyph is one 35-bit integer: seven rows of five bits, top row
# first, leftmost cell highest. A set bit is ink. Text is uppercased
# before drawing, so only capitals, digits and punctuation are needed.
GLYPHS = {
    32: 0x000000000,  # ' '
    33: 0x108421004,  # '!'
    36: 0x11f4717c4,  # '$'
    37: 0x6742222d3,  # '%'
    38: 0x32524564d,  # '&'
    39: 0x108800000,  # "'"
    40: 0x088842082,  # '('
    41: 0x208210888,  # ')'
    43: 0x0084f9080,  # '+'
    44: 0x000003188,  # ','
    45: 0x0000f8000,  # '-'
    46: 0x00000018c,  # '.'
    47: 0x044222110,  # '/'
    48: 0x3a75cc62e,  # '0'
    49: 0x11842108e,  # '1'
    50: 0x3a211111f,  # '2'
    51: 0x78217043e,  # '3'
    52: 0x08ca97c42,  # '4'
    53: 0x7e1e0862e,  # '5'
    54: 0x3a10f462e,  # '6'
    55: 0x7c2222108,  # '7'
    56: 0x3a317462e,  # '8'
    57: 0x3a317842e,  # '9'
    58: 0x018c03180,  # ':'
    61: 0x001f07c00,  # '='
    63: 0x3a2111004,  # '?'
    65: 0x11518fe31,  # 'A'
    66: 0x7a31f463e,  # 'B'
    67: 0x3e108420f,  # 'C'
    68: 0x7a318c63e,  # 'D'
    69: 0x7e10f421f,  # 'E'
    70: 0x7e10f4210,  # 'F'
    71: 0x3e10bc62e,  # 'G'
    72: 0x4631fc631,  # 'H'
    73: 0x38842108e,  # 'I'
    74: 0x1c4210a4c,  # 'J'
    75: 0x4654c5251,  # 'K'
    76: 0x42108421f,  # 'L'
    77: 0x4775ac631,  # 'M'
    78: 0x47359c631,  # 'N'
    79: 0x3a318c62e,  # 'O'
    80: 0x7a31f4210,  # 'P'
    81: 0x3a318d64d,  # 'Q'
    82: 0x7a31f5251,  # 'R'
    83: 0x3e107043e,  # 'S'
    84: 0x7c8421084,  # 'T'
    85: 0x46318c62e,  # 'U'
    86: 0x46318c544,  # 'V'
    87: 0x4631ad771,  # 'W'
    88: 0x462a22a31,  # 'X'
    89: 0x462a21084,  # 'Y'
    90: 0x7c222221f,  # 'Z'
}

BLANK = (".....",) * 7


def glyph(ch):
    """The seven five-cell rows of a glyph, decoded from its packed bits."""
    bits = GLYPHS.get(ord(ch))
    if bits is None:
        return BLANK
    rows = []
    for row_i in range(7):
        shift = 5 * (6 - row_i)
        rows.append("".join(
            "X" if (bits >> (shift + 4 - col)) & 1 else "."
            for col in range(5)))
    return tuple(rows)


def text_width(text, scale):
    """Pixel width of text at the given scale (one blank column per glyph)."""
    return len(text) * 6 * scale - scale


def wrap(text, width, scale):
    """Greedy word wrap; returns a list of lines that fit width pixels."""
    limit = max(1, width // (6 * scale))
    lines, current = [], ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if len(trial) <= limit:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class Page:
    """An RGB canvas backed by one bytearray, with text and rule helpers."""

    def __init__(self, width, height, bg):
        self.w, self.h = width, height
        self.px = bytearray(bg * (width * height))

    def fill(self, x, y, w, h, colour):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        r, g, b = colour
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                off = base + (xx - x0) * 3
                self.px[off] = r
                self.px[off + 1] = g
                self.px[off + 2] = b

    def hline(self, x, y, w, thick, colour):
        self.fill(x, y, w, thick, colour)

    def vline(self, x, y, h, thick, colour):
        self.fill(x, y, thick, h, colour)

    def disc(self, cx, cy, radius, colour):
        """A filled disc, drawn scanline by scanline."""
        for dy in range(-radius, radius + 1):
            half = int((radius * radius - dy * dy) ** 0.5)
            self.fill(cx - half, cy + dy, 2 * half + 1, 1, colour)

    def ring(self, cx, cy, radius, thick, colour):
        for dy in range(-radius, radius + 1):
            half = int((radius * radius - dy * dy) ** 0.5)
            inner = int(((radius - thick) ** 2 - dy * dy) ** 0.5) if abs(dy) < radius - thick else 0
            self.fill(cx - half, cy + dy, half - inner, 1, colour)
            self.fill(cx + inner, cy + dy, half - inner + 1, 1, colour)

    def draw_text(self, x, y, text, scale, colour):
        """Draw uppercased text; returns the x just past the last glyph."""
        cx = x
        for ch in text.upper():
            rows = glyph(ch)
            for row_i, row in enumerate(rows):
                for col_i, cell in enumerate(row):
                    if cell == 'X':
                        self.fill(cx + col_i * scale, y + row_i * scale,
                                  scale, scale, colour)
            cx += 6 * scale
        return cx

    def centred(self, y, text, scale, colour):
        self.draw_text((self.w - text_width(text, scale)) // 2, y,
                       text, scale, colour)

    def png(self):
        """Encode the canvas as a deterministic PNG (filter 0, level 9)."""
        raw = bytearray()
        stride = self.w * 3
        for yy in range(self.h):
            raw.append(0)
            raw += self.px[yy * stride:(yy + 1) * stride]
        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        out = bytearray(b"\x89PNG\r\n\x1a\n")
        out += self._chunk(b"IHDR", ihdr)
        out += self._chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        out += self._chunk(b"IEND", b"")
        return bytes(out)

    @staticmethod
    def _chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

# ---------------------------------------------------------------------------
# The day's stories. Each item: kicker, headline lines (already split to fit),
# and a two-line deck. Headlines are split by hand so no word is cut.
# ---------------------------------------------------------------------------
LEAD = {
    "kicker": "AFGHANISTAN",
    "headline": ["SCHOOL BLAST", "KILLS 7 PUPILS"],
    "deck": [
        "An explosives depot beside a middle school in Kunar province",
        "blows up on Saturday morning. Up to 99 people are hurt, and",
        "officials blame negligence at the depot. The toll may rise.",
    ],
}

STORIES = [
    {
        "kicker": "UKRAINE",
        "headline": ["RECORD DRONE", "NIGHT OVER RUSSIA"],
        "deck": [
            "Russia says it shot down 1,246 Ukrainian drones overnight,",
            "a record claim. Kyiv offers a Black Sea ceasefire for food.",
        ],
    },
    {
        "kicker": "RIYADH",
        "headline": ["MISSILE AT RIYADH", "SHOT DOWN"],
        "deck": [
            "Saudi defences intercept a Houthi cruise missile aimed at the",
            "capital, the third weapon fired at the kingdom in 72 hours.",
        ],
    },
    {
        "kicker": "GAZA",
        "headline": ["STRIKE KILLS", "2 MSF STAFF"],
        "deck": [
            "Two aid workers die outside a Gaza City clinic. Seventeen of",
            "the charity's staff have now been killed in Gaza.",
        ],
    },
    {
        "kicker": "TAIWAN",
        "headline": ["TAIWAN VOTES", "AS JETS CIRCLE"],
        "deck": [
            "Local elections and a vote on nuclear power are held as China",
            "sends 33 warplanes and 8 warships around the island.",
        ],
    },
    {
        "kicker": "GERMANY",
        "headline": ["RECORD 556BN", "EURO BUDGET"],
        "deck": [
            "The Bundestag passes the 2027 budget 317-260, with 210.4bn",
            "euros of new borrowing, the second-highest since the war.",
        ],
    },
    {
        "kicker": "KENYA",
        "headline": ["CULT LEADER GUILTY", "OF 123 DEATHS"],
        "deck": [
            "Paul Mackenzie is convicted of the manslaughter of followers",
            "he told to fast to death in the Shakahola forest.",
        ],
    },
]

STRIP = ("MARKETS: NASDAQ +2.31%  S&P 500 +1.60%  GOLD +3.75%  BRENT -3.98%")
ALSO = ("ALSO: AUSTRALIA - CONSERVATIVES SWEEP VICTORIA, ENDING 12 YEARS OF "
        "LABOR. PERU - ARMY HELICOPTER CRASH KILLS 8. ITALY REACH DAVIS CUP FINAL.")
FOOTER = "ALL STORIES FIRST REPORTED SATURDAY 28 NOVEMBER 2026 - SOURCES: AP, REUTERS"

MARGIN = 36
CONTENT_W = W - 2 * MARGIN


def draw_globe(page, cx, cy, radius):
    """A small wire globe: ring, equator, two meridians, polar caps."""
    page.ring(cx, cy, radius, 3, BLUE)
    page.hline(cx - radius, cy - 1, 2 * radius, 3, BLUE)
    page.hline(cx - radius, cy - radius // 2 - 1, 2 * radius, 2, BLUE)
    page.hline(cx - radius, cy + radius // 2 - 1, 2 * radius, 2, BLUE)
    page.vline(cx - 1, cy - radius, 2 * radius, 3, BLUE)
    # Meridian arcs, approximated by short vertical strokes that narrow.
    for dx in (-radius // 2, radius // 2):
        top = int((radius * radius - dx * dx) ** 0.5)
        page.vline(cx + dx - 1, cy - top, 2 * top, 2, BLUE)


def double_rule(page, y):
    page.hline(MARGIN, y, CONTENT_W, 3, RULE)
    page.hline(MARGIN, y + 6, CONTENT_W, 1, RULE)
    return y + 12


def story_block(page, x, y, width, story, head_scale, deck_scale):
    """Kicker, headline lines, deck wrapped to width; returns y below."""
    page.draw_text(x, y, story["kicker"], 2, RED)
    y += 16
    for line in story["headline"]:
        page.draw_text(x, y, line, head_scale, INK)
        y += 7 * head_scale + 4
    y += 2
    for line in wrap(" ".join(story["deck"]), width, deck_scale):
        page.draw_text(x, y, line, deck_scale, INK)
        y += 7 * deck_scale + 3
    return y


def build_page():
    page = Page(W, H, PAPER)
    # Outer frame.
    page.hline(14, 14, W - 28, 2, RULE)
    page.hline(14, H - 16, W - 28, 2, RULE)
    page.vline(14, 14, H - 28, 2, RULE)
    page.vline(W - 16, 14, H - 28, 2, RULE)

    y = 30
    # Masthead, with a small globe at each end.
    draw_globe(page, 92, y + 22, 22)
    draw_globe(page, W - 92, y + 22, 22)
    page.centred(y, "THE WORLD IN ONE DAY", 6, INK)
    y += 7 * 6 + 10
    page.centred(y, "SATURDAY 28 NOVEMBER 2026", 3, RED)
    y += 7 * 3 + 12
    y = double_rule(page, y)

    # Lead story, full width, larger type.
    y += 14
    lead_end = story_block(page, MARGIN, y, CONTENT_W, LEAD, 6, 2)
    y = lead_end + 6
    y = double_rule(page, y)

    # Six stories in two columns, three rows.
    col_w = (CONTENT_W - 28) // 2
    y += 16
    row_top = y
    for row in range(3):
        row_bottom = row_top
        for col in range(2):
            story = STORIES[row * 2 + col]
            x = MARGIN + col * (col_w + 28)
            bottom = story_block(page, x, row_top, col_w, story, 4, 2)
            row_bottom = max(row_bottom, bottom)
        page.vline(MARGIN + col_w + 14, row_top - 4,
                   row_bottom - row_top + 8, 1, GREY)
        row_top = row_bottom + 22
        if row < 2:
            page.hline(MARGIN, row_top - 9, CONTENT_W, 1, GREY)
    y = row_top + 2
    y = double_rule(page, y)

    # Markets strip, then the "also" line, then the footer.
    y += 12
    page.draw_text(MARGIN, y, STRIP, 2, BLUE)
    y += 7 * 2 + 8
    for line in wrap(ALSO, CONTENT_W, 2):
        page.draw_text(MARGIN, y, line, 2, INK)
        y += 7 * 2 + 3
    y += 6
    page.hline(MARGIN, y, CONTENT_W, 1, RULE)
    y += 10
    page.centred(y, FOOTER, 2, GREY)
    return page


def gate_refusals(data):
    """The competition's picture gate: at most 1 MiB, at most 1024x1024."""
    found = []
    if len(data) > 1048576:
        found.append("picture cap: entry.png is %s bytes (max 1,048,576)"
                     % f"{len(data):,}")
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        found.append("picture: entry.png is not a PNG")
    else:
        width, height = struct.unpack(">II", data[16:24])
        if width > 1024 or height > 1024:
            found.append("picture cap: entry.png is %dx%d pixels (max 1024x1024)"
                         % (width, height))
    return found


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = build_page().png()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    refusals = gate_refusals(data)
    if refusals:
        sys.stderr.write("main.py: wrote entry.png (%s bytes, 1024x1024), "
                         "but the gate refuses it:\n" % f"{len(data):,}")
        for line in refusals:
            sys.stderr.write("  %s\n" % line)
        return 1
    print("wrote %s (%s bytes, 1024x1024)" % (path, f"{len(data):,}"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
