#!/usr/bin/env python3
"""Render the Saturday 5 December 2026 world-news front page (1024x1024)."""
import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
INK = (24, 28, 34)
CREAM = (246, 238, 218)
NAVY = (13, 43, 62)
TEAL = (10, 92, 96)
AMBER = (238, 164, 32)
RED = (178, 38, 44)
PAPER = (252, 248, 236)
GREY = (92, 96, 104)
GREEN = (28, 122, 74)
SKY = (168, 205, 226)

F = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(size, bold=False, serif=False):
    path = FS if serif else (FB if bold else F % "")
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, width, fill=INK, leading=None, max_lines=9):
    x, y = xy
    leading = leading or int(fnt.size * 1.18)
    for line in wrap(draw, text, fnt, width)[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def chip(draw, x, y, label, colour):
    fnt = font(9, bold=True)
    w = int(draw.textlength(label, font=fnt)) + 10
    draw.rounded_rectangle([x, y, x + w, y + 16], 8, fill=colour)
    draw.text((x + 5, y + 3), label, font=fnt, fill=(255, 255, 255))
    return x + w


STATUS_COLOUR = {"CONFIRMED": GREEN, "REPORTED": (176, 106, 12), "CLAIM": RED}


def scene(draw, box, kind, seed):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    palettes = [(24, 64, 96), (96, 32, 40), (20, 84, 72), (74, 52, 110),
                (140, 78, 20), (38, 38, 66), (110, 44, 66)]
    bg = palettes[seed % len(palettes)]
    draw.rectangle(box, fill=bg)
    for i in range(7):
        cx = x0 + (i * 53 + seed * 29) % max(w, 1)
        cy = y0 + (i * 31 + seed * 17) % max(h, 1)
        r = 3 + (i + seed) % 5
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 230, 170))
    ground = y1 - max(10, h // 6)
    draw.rectangle([x0, ground, x1, y1], fill=(16, 22, 30))
    cx, cy = (x0 + x1) // 2, (y0 + ground) // 2
    s = min(w / 170.0, h / 92.0)
    white, gold = (245, 245, 240), AMBER
    if kind == "ballot":
        draw.rounded_rectangle([cx - 34*s, cy - 6*s, cx + 34*s, ground], 4, fill=white)
        draw.rectangle([cx - 22*s, cy - 2*s, cx + 22*s, cy + 5*s], fill=INK)
        draw.rectangle([cx - 16*s, cy - 46*s, cx + 16*s, cy - 4*s], fill=gold)
        draw.text((cx - 7*s, cy - 40*s), "X", font=font(max(12, int(24*s)), True), fill=INK)
        for dx in (-52, 44):
            draw.ellipse([cx + dx*s, ground - 34*s, cx + (dx + 18)*s, ground - 16*s], fill=(240, 200, 160))
            draw.rectangle([cx + (dx + 2)*s, ground - 16*s, cx + (dx + 16)*s, ground], fill=TEAL)
    elif kind == "missile":
        draw.polygon([(x0 + 18*s, ground), (cx, y0 + 12*s), (x1 - 30*s, ground)], fill=(30, 44, 58))
        for dx in (-46, -14, 22, 50):
            draw.rectangle([cx + dx*s, ground - 52*s, cx + (dx + 16)*s, ground], fill=(210, 216, 222))
            draw.rectangle([cx + (dx + 4)*s, ground - 44*s, cx + (dx + 12)*s, ground - 36*s], fill=gold)
        draw.line([x0 + 16*s, y0 + 18*s, cx + 30*s, cy], fill=gold, width=max(2, int(4*s)))
        draw.ellipse([cx + 22*s, cy - 12*s, cx + 48*s, cy + 14*s], fill=RED)
        draw.ellipse([cx + 30*s, cy - 6*s, cx + 42*s, cy + 6*s], fill=gold)
    elif kind == "court":
        draw.polygon([(cx - 58*s, cy - 26*s), (cx, cy - 56*s), (cx + 58*s, cy - 26*s)], fill=white)
        for dx in (-48, -26, -4, 18, 40):
            draw.rectangle([cx + dx*s, cy - 22*s, cx + (dx + 10)*s, ground - 8*s], fill=white)
        draw.rectangle([cx - 62*s, ground - 8*s, cx + 62*s, ground], fill=gold)
        draw.ellipse([cx - 10*s, cy - 48*s, cx + 10*s, cy - 28*s], fill=RED)
    elif kind in ("blast", "fire", "nuclear"):
        for dx, hh, col in ((-44, 58, (120, 130, 140)), (-14, 76, (170, 180, 190)), (20, 64, (110, 120, 132))):
            draw.rectangle([cx + dx*s, ground - hh*s, cx + (dx + 26)*s, ground], fill=col)
        for r, col in ((34, RED), (24, (240, 110, 30)), (14, gold)):
            draw.ellipse([cx - r*s, cy - r*s, cx + r*s, cy + r*s], fill=col)
        if kind == "nuclear":
            draw.ellipse([cx - 16*s, y0 + 4*s, cx + 16*s, y0 + 22*s], fill=(220, 226, 232))
            draw.rectangle([cx - 5*s, y0 + 20*s, cx + 5*s, max(y0 + 22*s, cy - 10*s)],
                           fill=(220, 226, 232))
    elif kind == "dam":
        draw.rectangle([x0, ground - 18*s, x1, ground], fill=(70, 140, 190))
        draw.polygon([(cx - 62*s, ground), (cx - 30*s, cy - 34*s), (cx + 34*s, cy - 34*s), (cx + 62*s, ground)], fill=(196, 200, 206))
        for dx in (-34, -10, 14):
            draw.line([cx + dx*s, cy - 30*s, cx + (dx + 8)*s, ground - 16*s], fill=SKY, width=max(2, int(5*s)))
        draw.ellipse([cx + 30*s, cy - 52*s, cx + 58*s, cy - 24*s], fill=RED)
    elif kind == "tunnel":
        draw.rounded_rectangle([cx - 64*s, cy - 48*s, cx + 64*s, ground], 26, fill=(52, 56, 64))
        draw.rounded_rectangle([cx - 48*s, cy - 34*s, cx + 48*s, ground], 20, fill=(18, 18, 22))
        draw.rectangle([cx - 34*s, ground - 30*s, cx + 30*s, ground - 8*s], fill=(220, 90, 40))
        for dx in (-24, 0, 24):
            draw.polygon([(cx + dx*s, ground - 58*s), (cx + (dx - 12)*s, ground - 28*s), (cx + (dx + 12)*s, ground - 28*s)], fill=gold)
    elif kind == "jet":
        draw.polygon([(cx - 62*s, cy + 16*s), (cx + 8*s, cy - 8*s), (cx + 64*s, cy - 22*s),
                      (cx + 30*s, cy + 6*s), (cx + 52*s, cy + 30*s), (cx + 6*s, cy + 18*s),
                      (cx - 30*s, cy + 34*s)], fill=(214, 222, 230))
        draw.ellipse([cx + 18*s, cy - 16*s, cx + 44*s, cy - 4*s], fill=SKY)
        draw.line([x0 + 10*s, ground - 6*s, cx - 40*s, cy + 22*s], fill=white, width=max(2, int(3*s)))
        for i in range(4):
            yy = ground - (8 + i * 7) * s
            draw.arc([cx - 58*s, yy - 14*s, cx - 18*s, yy + 14*s], 300, 80, fill=SKY, width=2)
    elif kind == "mine":
        draw.polygon([(x0 + 8*s, ground), (cx - 18*s, cy - 52*s), (cx + 28*s, ground)], fill=(150, 104, 62))
        draw.polygon([(cx - 6*s, ground), (cx + 40*s, cy - 38*s), (x1 - 8*s, ground)], fill=(120, 82, 48))
        draw.rectangle([cx - 8*s, ground - 34*s, cx + 24*s, ground], fill=(30, 26, 22))
        draw.line([cx + 8*s, ground - 34*s, cx + 8*s, cy - 58*s], fill=white, width=max(2, int(3*s)))
        draw.polygon([(cx + 8*s, cy - 58*s), (cx + 34*s, cy - 50*s), (cx + 8*s, cy - 42*s)], fill=RED)
    elif kind == "mic":
        draw.ellipse([cx - 20*s, cy - 56*s, cx + 20*s, cy - 10*s], fill=(40, 44, 52))
        draw.arc([cx - 34*s, cy - 34*s, cx + 34*s, cy + 30*s], 0, 180, fill=gold, width=max(2, int(4*s)))
        draw.line([cx, cy + 28*s, cx, ground], fill=white, width=max(2, int(5*s)))
        draw.rectangle([cx - 42*s, ground - 8*s, cx + 42*s, ground], fill=TEAL)
        for dx in (-58, 46):
            draw.ellipse([cx + dx*s, ground - 40*s, cx + (dx + 20)*s, ground - 20*s], fill=(240, 200, 160))
    elif kind == "tanker":
        draw.rectangle([x0, ground - 14*s, x1, ground], fill=(36, 96, 140))
        draw.polygon([(cx - 66*s, ground - 16*s), (cx + 66*s, ground - 16*s), (cx + 48*s, ground - 2*s), (cx - 48*s, ground - 2*s)], fill=(34, 38, 46))
        for dx in (-52, -24, 4):
            draw.rectangle([cx + dx*s, ground - 38*s, cx + (dx + 24)*s, ground - 16*s], fill=RED if dx == -24 else gold)
        draw.rectangle([cx + 36*s, ground - 58*s, cx + 54*s, ground - 16*s], fill=white)
        draw.ellipse([cx - 16*s, cy - 54*s, cx + 18*s, cy - 20*s], fill=(240, 110, 30))
    elif kind == "chart":
        pts = [(x0 + 14*s, cy - 34*s), (cx - 34*s, cy - 10*s), (cx - 8*s, cy - 22*s),
               (cx + 22*s, cy + 18*s), (x1 - 16*s, ground - 18*s)]
        draw.line(pts, fill=RED, width=max(3, int(5*s)), joint="curve")
        draw.ellipse([cx - 30*s, cy - 42*s, cx + 30*s, cy + 18*s], outline=gold, width=max(3, int(5*s)))
        draw.text((cx - 11*s, cy - 34*s), "B", font=font(max(14, int(42*s)), True), fill=gold)
        for i in range(5):
            bx = x0 + (18 + i * 30) * s
            draw.rectangle([bx, ground - (18 + (i * 13) % 34) * s, bx + 14*s, ground], fill=TEAL)
    elif kind == "podium":
        draw.polygon([(cx - 40*s, ground), (cx - 30*s, cy), (cx + 30*s, cy), (cx + 40*s, ground)], fill=(96, 58, 34))
        draw.ellipse([cx - 14*s, cy - 58*s, cx + 14*s, cy - 30*s], fill=(240, 200, 160))
        draw.rectangle([cx - 20*s, cy - 30*s, cx + 20*s, cy + 4*s], fill=NAVY)
        draw.polygon([(cx - 6*s, cy - 28*s), (cx + 6*s, cy - 28*s), (cx, cy - 6*s)], fill=RED)
        draw.rectangle([x0 + 14*s, cy - 60*s, x0 + 44*s, ground], fill=(40, 70, 150))
        for i in range(4):
            draw.rectangle([x0 + 14*s, cy - (60 - i * 16)*s, x0 + 44*s, cy - (52 - i * 16)*s], fill=RED)
    draw.rectangle(box, outline=(255, 255, 255), width=2)


HEROES = [
    (1, "AFRICA · ELECTION", "CONFIRMED", "ballot",
     "Gambia votes on Barrow's third term",
     "Marble ballots cast Saturday; Barrow faces six challengers including "
     "Darboe. Counting under way; result due Sunday."),
    (2, "MIDDLE EAST · GULF", "REPORTED", "missile",
     "Missile toward Riyadh intercepted, Saudi says",
     "Air defences reported destroying a Houthi ballistic missile aimed at the "
     "capital zone, a third night of attacks; threats to landmarks also reported."),
    (3, "AMERICAS · JUSTICE", "CONFIRMED", "court",
     "Fort Hood execution scheduled Saturday",
     "Nidal Hasan, who killed 13 people at the Texas base in 2009, faced a firing "
     "squad — the first US military execution scheduled since 1961."),
]

CARDS = [
    (4, "EUROPE · WAR", "CONFIRMED", "blast", "Kyiv strike kills four",
     "Ballistic missile hit a shopping centre; 26 wounded in the capital."),
    (5, "EUROPE · WAR", "CLAIM", "dam", "Kaniv dam reported hit",
     "Dnipro River dam damaged and closed to traffic, officials claimed."),
    (6, "ASIA · DISASTER", "CONFIRMED", "tunnel", "Fujian tunnel fire kills 26",
     "Truck blaze on G15 expressway; 10 hospitalised, five detained."),
    (7, "MIDDLE EAST · AIR", "CLAIM", "jet", "F-16 lost near Hormuz",
     "Pilot rescued; Iran claimed friendly fire. Cause unconfirmed."),
    (8, "ASIA · CONFLICT", "REPORTED", "mine", "Reko Diq siege: eight hostages dead",
     "Army killed all seven gunmen at Pakistan copper-gold mine."),
    (9, "MIDDLE EAST · TALKS", "REPORTED", "mic", "Doha: Iran holds firm",
     "Araghchi warned Hormuz could spiral 'out of control' at any moment."),
    (10, "MIDDLE EAST · SEA", "REPORTED", "tanker", "Tanker hit off Fujairah",
     "Projectile struck 18 nautical miles east; all 33 crew safe."),
    (11, "GLOBAL · MARKETS", "REPORTED", "chart", "Bitcoin slides under $42,000",
     "Intraday low near $41,690 before recovering toward $43,400."),
    (12, "EUROPE · DISASTER", "REPORTED", "nuclear", "Sarov blast kills five",
     "Friday fire at Russian nuclear centre reported Saturday."),
    (13, "AMERICAS · POLITICS", "REPORTED", "podium", "Waltz named press secretary",
     "UN ambassador to start 1 January, announced Friday night."),
]

ALSO = [
    (14, "REPORTED", "Hezbollah chief Qassem launches protest campaign in Beirut."),
    (15, "CONFIRMED", "Ukraine: Zaporizhzhia drone injures five by Christmas tree."),
    (16, "CLAIM", "Artex: FBI warns agentic AI tools automate cyber intrusions."),
    (17, "CONFIRMED", "Gambia: about 1.14 million voters registered for marble vote."),
    (18, "REPORTED", "Kharkiv bus-station strike kills six, wounds 13, reports say."),
    (19, "CONFIRMED", "Ukraine totals: at least 12 dead in overnight Russian attacks."),
    (20, "CLAIM", "IRGC claims five tankers exploded east of Hormuz; unverified."),
    (21, "REPORTED", "Reko Diq operations suspended; 1,000+ workers evacuated."),
    (22, "REPORTED", "Doha Forum hears Iran debate its nuclear-weapons doctrine."),
    (23, "REPORTED", "Second tanker incident reported at anchor off Fujairah."),
    (24, "REPORTED", "Hezbollah unrest: 13 arrested, five soldiers wounded Friday."),
]

KPIS = [("26", "Fujian dead"), ("8", "Reko hostages"), ("4", "Kyiv dead"),
        ("1.14m", "Gambia voters"), ("$43.4k", "Bitcoin"), ("33", "crew safe"),
        ("13", "Fort Hood 2009")]


def panel(draw, box, item, scene_h, head_size, deck_size):
    num, tag, status, kind, head, deck = item
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 8, fill=PAPER, outline=(190, 178, 150), width=1)
    scene(draw, (x0 + 5, y0 + 5, x1 - 5, y0 + scene_h), kind, num * 3 + 1)
    draw.ellipse([x0 + 9, y0 + 9, x0 + 35, y0 + 35], fill=RED)
    draw.text((x0 + 22, y0 + 22), str(num), font=font(14, True),
              fill=(255, 255, 255), anchor="mm")
    y = y0 + scene_h + 6
    draw.text((x0 + 9, y), tag, font=font(8 if head_size < 16 else 9, True), fill=TEAL)
    chip_w = int(draw.textlength(status, font=font(9, True))) + 10
    chip(draw, x1 - chip_w - 7, y - 2, status, STATUS_COLOUR[status])
    y += 17
    y = text_block(draw, (x0 + 9, y), head, font(head_size, True, serif=True),
                   x1 - x0 - 18, leading=int(head_size * 1.12), max_lines=3)
    text_block(draw, (x0 + 9, y + 2), deck, font(deck_size),
               x1 - x0 - 18, fill=(52, 56, 64), leading=int(deck_size * 1.22),
               max_lines=4)


def world_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 8, fill=(196, 222, 232), outline=TEAL, width=2)
    draw.text((x0 + 12, y0 + 8), "WHERE IT HAPPENED", font=font(13, True), fill=NAVY)
    draw.text((x1 - 12, y0 + 9), "pins = story numbers", font=font(10),
              fill=GREY, anchor="ra")
    land = (238, 226, 188)
    blobs = [
        # North America, South America, Europe, Africa, Asia, SE Asia, Australia
        [(18, 78), (52, 48), (108, 34), (152, 46), (146, 76), (122, 92),
         (126, 112), (102, 128), (84, 112), (58, 118), (36, 104)],
        [(108, 140), (140, 134), (158, 160), (146, 206), (126, 238),
         (112, 204), (100, 168)],
        [(226, 66), (258, 44), (300, 48), (318, 72), (296, 92), (268, 88),
         (252, 104), (232, 92)],
        [(232, 116), (282, 104), (322, 124), (316, 168), (292, 216),
         (264, 224), (244, 176), (228, 142)],
        [(318, 70), (372, 36), (452, 34), (486, 66), (462, 104), (420, 96),
         (404, 126), (372, 108), (340, 122), (322, 96)],
        [(398, 132), (436, 126), (452, 158), (428, 186), (404, 164)],
        [(430, 202), (478, 196), (492, 224), (458, 242), (432, 228)],
    ]
    mx, my = x0 + 8, y0 + 34
    sx, sy = (x1 - x0 - 16) / 500.0, (y1 - y0 - 74) / 262.0
    for blob in blobs:
        draw.polygon([(mx + px * sx, my + py * sy) for px, py in blob],
                     fill=land, outline=(170, 152, 108))
    pins = [(1, 238, 132), (2, 326, 112), (3, 92, 104), (4, 298, 70),
            (5, 306, 82), (6, 444, 108), (7, 342, 108), (8, 378, 112),
            (9, 334, 122), (10, 352, 118), (11, 132, 178), (12, 338, 58),
            (13, 122, 88), (14, 312, 100), (15, 312, 90), (16, 108, 76)]
    for num, px, py in pins:
        cx, cy = mx + px * sx, my + py * sy
        draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=RED,
                     outline=(255, 255, 255), width=2)
        draw.text((cx, cy), str(num), font=font(10, True),
                  fill=(255, 255, 255), anchor="mm")
    draw.text((x0 + 12, y1 - 24),
              "1 Banjul · 2 Riyadh · 3 Texas · 4-5 Ukraine · 6 Fujian · 7-10 Gulf · 8 Reko Diq",
              font=font(10), fill=NAVY)



def render(path):
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=(18, 52, 66))
    d.rectangle([8, 8, W - 8, H - 8], fill=CREAM)
    # Masthead: dark block left, amber date block right (offset geometry).
    d.rectangle([8, 8, 690, 96], fill=NAVY)
    d.rectangle([690, 8, W - 8, 96], fill=AMBER)
    d.text((24, 16), "THE SATURDAY LEDGER", font=font(37, True, serif=True),
           fill=(255, 246, 220))
    d.text((26, 62), "World news in one page  ·  every claim labelled",
           font=font(15), fill=SKY)
    d.text((1000, 14), "Saturday", font=font(30, True, serif=True),
           fill=INK, anchor="ra")
    d.text((1000, 50), "5 December 2026", font=font(21, True), fill=INK, anchor="ra")
    d.text((1000, 76), "24 STORIES · 13 SCENES", font=font(12, True),
           fill=(110, 62, 0), anchor="ra")
    # KPI strip: seven numbers, meaning stated under each.
    d.rectangle([8, 96, W - 8, 140], fill=RED)
    kw = (W - 16) / 7.0
    for i, (value, label) in enumerate(KPIS):
        cx = 8 + kw * i + kw / 2
        if i:
            d.line([8 + kw * i, 102, 8 + kw * i, 134], fill=(220, 130, 130), width=1)
        d.text((cx, 99), value, font=font(21, True), fill=(255, 255, 255), anchor="ma")
        d.text((cx, 123), label, font=font(10), fill=(255, 224, 210), anchor="ma")
    # Heroes: one wide left, two stacked-width right.
    panel(d, (16, 148, 448, 372), HEROES[0], 104, 24, 13)
    panel(d, (456, 148, 734, 372), HEROES[1], 88, 19, 12)
    panel(d, (742, 148, 1008, 372), HEROES[2], 88, 19, 12)
    # Ten cards, five across, two rows.
    cw, chh, gap = 193, 138, 7
    for i, item in enumerate(CARDS):
        col, row = i % 5, i // 5
        x = 16 + col * (cw + gap)
        y = 380 + row * (chh + gap)
        panel(d, (x, y, x + cw, y + chh), item, 48, 14, 10)
    # Map left, ALSO + DATE CHECK right.
    world_map(d, (16, 670, 512, 972))
    d.rounded_rectangle([520, 670, 1008, 972], 8, fill=PAPER,
                        outline=(190, 178, 150), width=1)
    d.rectangle([520, 670, 1008, 700], fill=TEAL)
    d.text((534, 677), "ALSO ON SATURDAY", font=font(15, True), fill=(255, 255, 255))
    d.text((994, 679), "14-24", font=font(12, True), fill=SKY, anchor="ra")
    y = 708
    for num, status, line in ALSO:
        d.ellipse([532, y, 552, y + 20], fill=NAVY)
        d.text((542, y + 10), str(num), font=font(10, True),
               fill=(255, 255, 255), anchor="mm")
        chip(d, 558, y + 1, status, STATUS_COLOUR[status])
        y = text_block(d, (652, y - 1), line, font(11), 344,
                       leading=13, max_lines=2) + 3
    d.rounded_rectangle([532, 896, 996, 962], 8, fill=(255, 244, 214),
                        outline=AMBER, width=2)
    d.text((544, 902), "DATE CHECK — Saturday 5 December 2026",
           font=font(13, True), fill=(130, 72, 0))
    text_block(d, (544, 922),
               "Friday items labelled (F-16, Sarov, Waltz). Gambia result due "
               "Sunday — not claimed. Fort Hood: scheduled, no outcome asserted.",
               font(11), 440, fill=(84, 58, 20), leading=14, max_lines=3)
    # Footer.
    d.rectangle([8, 978, W - 8, H - 8], fill=NAVY)
    d.text((24, 986), "Sources checked 5 Dec: AP · Reuters · Al Jazeera · Dawn · UKMTO · FBI PSA",
           font=font(12, True), fill=(255, 246, 220))
    d.text((1000, 986), "CONFIRMED / REPORTED / CLAIM on every story",
           font=font(11), fill=SKY, anchor="ra")
    img.save(path, "PNG")
    return path


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    print(render(out))
