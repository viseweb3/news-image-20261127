#!/usr/bin/env python3
"""World news in one image - Friday 27 November 2026.

Pure-standard-library program: draws a one-page newspaper front page
summarising the day's world news and writes it as a PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Stories are the events reported on Friday 27 November 2026:
  - EU summit in Brussels ends after 12+ hours with no deal on the
    2028-2034 budget or a 45bn euro loan for Ukraine
  - Drone attack in Kuwait kills two Italian technicians; Kuwait and
    Italy blame Iran, Tehran denies it and offers a joint probe
  - US forces disable a ship breaching the Iran blockade in the Gulf
    of Oman; Iran vows action "from the air and sea"
  - Houthi strike on Saudi Aramco's Jazan refinery kills one worker;
    Brent crude nears $98 a barrel
  - Russia launches 155 drones at Ukraine overnight; 110 downed,
    one killed in Zaporizhzhia; Estonia scrambles NATO jets
  - Ebola outbreak in DR Congo passes 12,000 cases, 5,904 dead
  - New Zealand's final election count leaves parliament hung:
    ruling coalition 65 of 130 seats, one short of a majority

Deterministic: no network, no randomness, no timestamps in the PNG,
so two runs write identical bytes.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# --- palette ---------------------------------------------------------------
PAPER = (247, 243, 232)
INK = (18, 18, 20)
NAVY = (16, 34, 64)
RED = (176, 32, 22)
BLUE = (28, 88, 138)
TEAL = (14, 110, 110)
ORANGE = (206, 100, 20)
GREEN = (38, 118, 66)
GRAY = (98, 96, 88)
LIGHT = (255, 255, 255)
GOLD = (190, 138, 40)
CREAM = (236, 230, 212)
DARKRED = (122, 20, 14)

# --- canvas ----------------------------------------------------------------
px = bytearray(PAPER * W * H)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def rect(x, y, w, h, color):
    for yy in range(y, y + h):
        if 0 <= yy < H:
            i = (yy * W + max(x, 0)) * 3
            j = (yy * W + min(x + w, W)) * 3
            if j > i:
                px[i:j] = bytes(color) * ((j - i) // 3)


def hline(x, y, w, color, t=1):
    rect(x, y, w, t, color)


def vline(x, y, h, color, t=1):
    rect(x, y, t, h, color)


def disc(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                put(xx, yy, color)


def ring(cx, cy, r, color, t=2):
    for yy in range(cy - r - 1, cy + r + 2):
        for xx in range(cx - r - 1, cx + r + 2):
            d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
            if abs(d - r) <= t / 2:
                put(xx, yy, color)


def star(cx, cy, r, color):
    # five-pointed star, points up
    import math
    pts = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    for yy in range(int(cy - r) - 1, int(cy + r) + 2):
        for xx in range(int(cx - r) - 1, int(cx + r) + 2):
            if _inside_poly(xx + 0.5, yy + 0.5, pts):
                put(xx, yy, color)


def _inside_poly(x, y, pts):
    inside = False
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xi:
                inside = not inside
    return inside


# --- 5x7 bitmap font: 7 rows of 5 bits each --------------------------------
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
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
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
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, color, scale=2):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT["?"])
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    rect(cx + c * scale, y + r * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_center(x0, x1, y, s, color, scale=2):
    w = text_w(s, scale)
    return draw_text(x0 + max(0, (x1 - x0 - w) // 2), y, s, color, scale)


def wrap(s, max_w, scale):
    words = s.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(x, y, w, s, color, scale=2, leading=None):
    lh = leading if leading is not None else 7 * scale + 4
    yy = y
    for line in wrap(s, w, scale):
        draw_text(x, yy, line, color, scale)
        yy += lh
    return yy


# --- PNG writer (pure stdlib, no metadata) ---------------------------------
def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# --- layout ----------------------------------------------------------------
M = 26                      # outer margin
CW = W - 2 * M              # content width

# masthead
rect(0, 0, W, 12, NAVY)
draw_text_center(M, W - M, 30, "THE WORLD IN ONE DAY", INK, 6)
draw_text_center(M, W - M, 76, "FRIDAY 27 NOVEMBER 2026", RED, 3)
hline(M, 108, CW, INK, 3)
hline(M, 113, CW, INK, 1)
draw_text_center(M, W - M, 122, "THE DAY'S WORLD NEWS - ONE PAGE - ONE PICTURE", GRAY, 2)

# --- lead story: EU summit -------------------------------------------------
LY, LH = 148, 190
rect(M, LY, CW, LH, LIGHT)
for i in range(3):
    hline(M, LY + i, CW, INK, 1)
    hline(M, LY + LH - 1 - i, CW, INK, 1)
    vline(M + i, LY, LH, INK, 1)
    vline(M + CW - 1 - i, LY, LH, INK, 1)
rect(M + 3, LY + 3, 130, 24, RED)
draw_text(M + 12, LY + 8, "TOP STORY", LIGHT, 2)
# EU flag circle of stars, cracked, with a clear band for the label
import math
fcx, fcy, fr = M + 840, LY + 98, 72
disc(fcx, fcy, fr, NAVY)
ring(fcx, fcy, fr, GOLD, 2)
for k in range(12):
    ang = -math.pi / 2 + k * math.pi / 6
    star(fcx + int(54 * math.cos(ang)), fcy + int(54 * math.sin(ang)), 7, GOLD)
for t in range(0, 146, 3):
    put(fcx - 70 + t, fcy - 58 + int(0.55 * t) + (t % 7 - 3), LIGHT)
    put(fcx - 70 + t, fcy - 57 + int(0.55 * t) + (t % 7 - 3), LIGHT)
rect(fcx - 52, fcy - 18, 104, 42, NAVY)
draw_text_center(fcx - fr, fcx + fr, fcy - 12, "45 BN", LIGHT, 3)
draw_text_center(fcx - fr, fcx + fr, fcy + 12, "NO DEAL", GOLD, 2)
tx = M + 20
draw_text(tx, LY + 42, "EU SUMMIT ENDS WITH", INK, 4)
draw_text(tx, LY + 78, "NO DEAL ON UKRAINE CASH", INK, 4)
para(tx, LY + 112, 620,
     "LEADERS IN BRUSSELS TALKED FOR MORE THAN 12 HOURS AND STILL COULD NOT "
     "AGREE THE 2028-2034 BUDGET OR A 45 BILLION EURO LOAN FOR UKRAINE IN "
     "2027. 24 STATES BACKED IT. THE DECISION SLIPS TO DECEMBER.",
     INK, 2, leading=17)

# --- story panel helper ----------------------------------------------------
# Headline spans the full width; body runs in a left column and the
# illustration sits in a box at the bottom right, so nothing overlaps.
def panel(x, y, w, h, tag, tagcolor, headline, body, art):
    rect(x, y, w, h, LIGHT)
    for i in range(2):
        hline(x, y + i, w, INK, 1)
        hline(x, y + h - 1 - i, w, INK, 1)
        vline(x + i, y, h, INK, 1)
        vline(x + w - 1 - i, y, h, INK, 1)
    rect(x + 3, y + 3, text_w(tag, 2) + 14, 22, tagcolor)
    draw_text(x + 10, y + 7, tag, LIGHT, 2)
    yy = y + 34
    for line in wrap(headline, w - 20, 3):
        draw_text(x + 10, yy, line, INK, 3)
        yy += 28
    para(x + 10, yy + 2, w - 178, body, INK, 2, leading=17)
    art(x + w - 158, yy + 2)


def art_drone(ax, ay):
    # drone silhouette over a skyline
    rect(ax, ay + 52, 130, 44, CREAM)
    rect(ax + 8, ay + 30, 18, 26, GRAY)
    rect(ax + 56, ay + 18, 18, 38, GRAY)
    rect(ax + 100, ay + 36, 18, 20, GRAY)
    disc(ax + 62, ay + 6, 5, INK)
    hline(ax + 20, ay + 6, 84, INK, 3)
    disc(ax + 20, ay + 6, 9, INK)
    disc(ax + 104, ay + 6, 9, INK)


def art_ship(ax, ay):
    # tanker on waves inside a blockade ring
    rect(ax, ay + 34, 140, 26, NAVY)
    rect(ax + 30, ay + 12, 60, 22, BLUE)
    rect(ax + 52, ay + 2, 8, 12, INK)
    ring(ax + 70, ay + 30, 58, RED, 3)
    hline(ax, ay + 66, 140, BLUE, 2)
    hline(ax + 10, ay + 72, 120, BLUE, 2)


def art_flame(ax, ay):
    # refinery towers with a flame
    rect(ax + 10, ay + 20, 26, 62, GRAY)
    rect(ax + 52, ay + 34, 26, 48, GRAY)
    rect(ax + 94, ay + 10, 26, 72, GRAY)
    rect(ax, ay + 80, 140, 6, INK)
    disc(ax + 107, ay + 4, 12, ORANGE)
    disc(ax + 107, ay + 6, 7, GOLD)
    disc(ax + 107, ay + 8, 3, RED)


def art_drones(ax, ay):
    # swarm of small drones
    for dx, dy in [(10, 10), (52, 26), (96, 6), (30, 52), (76, 56), (120, 40)]:
        disc(ax + dx, ay + dy, 4, INK)
        hline(ax + dx - 10, ay + dy, 20, INK, 2)
    draw_text(ax + 8, ay + 74, "155 DRONES", RED, 2)


def art_virus(ax, ay):
    # virus: spiked circle
    cx, cy = ax + 60, ay + 34
    for k in range(10):
        ang = k * math.pi / 5
        disc(cx + int(30 * math.cos(ang)), cy + int(30 * math.sin(ang)), 5, RED)
    disc(cx, cy, 26, RED)
    disc(cx - 8, cy - 8, 6, LIGHT)
    disc(cx + 9, cy + 7, 4, LIGHT)
    draw_text(ax + 6, ay + 72, "12,021 CASES", RED, 2)


def art_ballot(ax, ay):
    # ballot box, one seat short: 65 of 130
    rect(ax + 20, ay + 40, 100, 52, NAVY)
    rect(ax + 10, ay + 30, 120, 12, NAVY)
    rect(ax + 58, ay + 8, 24, 26, LIGHT)


# --- story grid ------------------------------------------------------------
GY = 352
GH = 182
GW = (CW - 16) // 2
panel(M, GY, GW, GH, "MIDDLE EAST", DARKRED,
      "DRONE ATTACK IN KUWAIT KILLS TWO ITALIANS",
      "KUWAIT AND ITALY BLAME IRAN FOR THE STRIKE ON AN AIR DEFENCE SITE. "
      "TEHRAN DENIES IT AND OFFERS A JOINT PROBE.",
      art_drone)
panel(M + GW + 16, GY, GW, GH, "MIDDLE EAST", NAVY,
      "US DISABLES SHIP BREAKING IRAN BLOCKADE",
      "A US AIRCRAFT HIT THE M.V. PACIFIC ARCHER IN THE GULF OF OMAN. "
      "IRAN VOWS ACTION FROM THE AIR AND SEA.",
      art_ship)

GY2 = GY + GH + 10
panel(M, GY2, GW, GH, "ENERGY", ORANGE,
      "HOUTHIS HIT SAUDI REFINERY AS OIL NEARS $98",
      "A STRIKE ON ARAMCO'S JAZAN REFINERY KILLED ONE WORKER. BRENT CRUDE "
      "ROSE TO $97.71.",
      art_flame)
panel(M + GW + 16, GY2, GW, GH, "UKRAINE", BLUE,
      "RUSSIA FIRES 155 DRONES AT UKRAINE",
      "AIR DEFENCES DOWNED 110, BUT STRIKES HIT 27 PLACES AND ONE MAN WAS "
      "KILLED IN ZAPORIZHZHIA. ESTONIA SCRAMBLED NATO JETS.",
      art_drones)

GY3 = GY2 + GH + 10
panel(M, GY3, GW, GH, "AFRICA", RED,
      "EBOLA IN CONGO PASSES 12,000 CASES",
      "THE OUTBREAK HAS REACHED 12,021 INFECTIONS AND 5,904 DEATHS. "
      "FIGHTING IN ITURI IS FORCING AID WORKERS OUT.",
      art_virus)
panel(M + GW + 16, GY3, GW, GH, "PACIFIC", TEAL,
      "NEW ZEALAND VOTE LEAVES PARLIAMENT HUNG",
      "THE FINAL COUNT GIVES THE RULING COALITION 65 OF 130 SEATS, ONE SHORT "
      "OF A MAJORITY. THE OPPORTUNITY PARTY NOW DECIDES.",
      art_ballot)

# --- ticker ----------------------------------------------------------------
TY = GY3 + GH + 10
rect(M, TY, CW, 62, NAVY)
draw_text(M + 12, TY + 8, "ALSO TODAY", GOLD, 2)
para(M + 12, TY + 30, CW - 24,
     "GAZA STRIKES KILL 10 - KARACHI COLLAPSE TOLL 7 - THANKSGIVING STORM "
     "CUTS POWER TO 800,000 - SPAIN VOTES SUNDAY - DUTERTE TRIAL OPENS MONDAY",
     LIGHT, 2, leading=17)
hline(M, TY + 70, CW, INK, 2)
draw_text_center(M, W - M, TY + 78,
                 "SOURCES: AP - REUTERS - AFP - 27 NOVEMBER 2026", GRAY, 2)

# --- write -----------------------------------------------------------------
out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out, exist_ok=True)
write_png(os.path.join(out, "entry.png"))
print("wrote", os.path.join(out, "entry.png"))
