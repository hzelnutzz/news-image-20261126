#!/usr/bin/env python3
"""Draw the make.fun news-image entry: a 1024x1024 broadsheet front page.

Covers the world news of Thursday 26 November 2026.

Fully deterministic: fixed layout, fixed fonts, no randomness, no clock reads.
Output: entry.png (RGB, 1024x1024) in the repository root.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 44
CONTENT_W = W - 2 * M

PAPER = (250, 247, 239)
INK = (24, 22, 19)
GREY = (86, 82, 74)
LIGHT = (172, 166, 154)
HAIR = (204, 198, 186)
RED = (158, 32, 38)
TINT = (242, 236, 224)
WHITE = (253, 251, 246)

FONT_DIR = "/usr/share/fonts/truetype/liberation/"
SERIF_BOLD = FONT_DIR + "LiberationSerif-Bold.ttf"
SERIF = FONT_DIR + "LiberationSerif-Regular.ttf"
SERIF_IT = FONT_DIR + "LiberationSerif-Italic.ttf"
SANS_BOLD = FONT_DIR + "LiberationSans-Bold.ttf"
SANS = FONT_DIR + "LiberationSans-Regular.ttf"

_fonts = {}


def F(path, size):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def tracked_w(draw, text, fnt, tracking):
    if not text:
        return 0
    return sum(text_w(draw, ch, fnt) for ch in text) + tracking * (len(text) - 1)


def draw_tracked(draw, x, y, text, fnt, fill, tracking):
    cx = x
    for ch in text:
        draw.text((cx, y), ch, font=fnt, fill=fill)
        cx += text_w(draw, ch, fnt) + tracking


def draw_tracked_center(draw, y, text, fnt, fill, tracking):
    x = (W - tracked_w(draw, text, fnt, tracking)) / 2
    draw_tracked(draw, x, y, text, fnt, fill, tracking)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_headline(draw, text, path, max_w, max_lines, hi, lo):
    """Largest size whose wrapped headline fits the width in max_lines."""
    for size in range(hi, lo - 1, -1):
        fnt = F(path, size)
        lines = wrap(draw, text, fnt, max_w)
        if len(lines) <= max_lines:
            return fnt, lines, size
    size = lo
    fnt = F(path, size)
    lines = wrap(draw, text, fnt, max_w)
    while len(lines) > max_lines and size > 8:
        size -= 1
        fnt = F(path, size)
        lines = wrap(draw, text, fnt, max_w)
    return fnt, lines, size


def rule(draw, x0, y, x1, fill=HAIR, width=1):
    draw.rectangle([x0, y, x1, y + width - 1], fill=fill)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Page frame ------------------------------------------------------------
    d.rectangle([16, 16, W - 17, H - 17], outline=HAIR, width=1)

    # Masthead --------------------------------------------------------------
    kicker_f = F(SANS_BOLD, 11)
    draw_tracked_center(
        d, 28, "THE GLOBAL EDITION  ·  THURSDAY, NOVEMBER 26, 2026", kicker_f, RED, 2.2
    )

    mast_f = F(SERIF_BOLD, 96)
    mast = "THE WORLD"
    draw_tracked_center(d, 40, mast, mast_f, INK, 1.5)
    rule(d, M, 146, W - M, INK, 2)

    # Dateline strip --------------------------------------------------------
    d.rectangle([M, 152, W - M, 192], fill=TINT)
    date_f = F(SANS_BOLD, 24)
    d.text((M + 12, 158), "THURSDAY 26 NOVEMBER 2026", font=date_f, fill=INK)

    box_x1 = W - M - 4
    box_x0 = box_x1 - 166
    d.rectangle([box_x0, 155, box_x1, 189], fill=RED)
    banner_f = F(SANS_BOLD, 19)
    banner = "26 NOV 2026"
    draw_tracked(
        d,
        box_x0 + (box_x1 - box_x0 - tracked_w(d, banner, banner_f, 1.4)) / 2,
        161,
        banner,
        banner_f,
        WHITE,
        1.4,
    )

    meta_f = F(SANS, 11)
    meta = "VOL. 1  ·  NO. 335"
    draw_tracked(d, box_x0 - 14 - tracked_w(d, meta, meta_f, 0.8), 165,
                 meta, meta_f, GREY, 0.8)
    rule(d, M, 192, W - M, INK, 2)
    rule(d, M, 197, W - M, HAIR, 1)

    # Lead story: Thanksgiving storms in the United States ------------------
    lead_top = 206
    lead_bottom = 456
    d.rectangle([M, lead_top, W - M, lead_bottom], fill=WHITE, outline=HAIR, width=1)
    d.rectangle([M, lead_top, M + 6, lead_bottom], fill=RED)

    lead_x = M + 24
    lead_w = W - M - 24 - lead_x
    lab_f = F(SANS_BOLD, 11)
    draw_tracked(d, lead_x, lead_top + 12,
                 "LEAD STORY  ·  UNITED STATES  ·  EXTREME WEATHER", lab_f, RED, 1.6)

    lead_f, lead_lines, lead_size = fit_headline(
        d,
        "THANKSGIVING STORMS FLOOD US STREETS AND TEAR OFF ROOFS",
        SERIF_BOLD,
        lead_w,
        2,
        50,
        34,
    )
    y = lead_top + 28
    lead_lh = int(lead_size * 1.06)
    for line in lead_lines:
        d.text((lead_x, y), line, font=lead_f, fill=INK)
        y += lead_lh

    y += 8
    deck_f = F(SERIF_IT, 17)
    lead_deck = (
        "Severe storms flooded streets and tore off roofs across the United States, "
        "affecting hundreds of thousands as Thanksgiving weekend began."
    )
    for line in wrap(d, lead_deck, deck_f, 620):
        d.text((lead_x, y), line, font=deck_f, fill=GREY)
        y += 22

    # Lead fact band
    band_top = lead_bottom - 56
    d.rectangle([M + 7, band_top, W - M - 1, lead_bottom - 1], fill=TINT)
    rule(d, lead_x, band_top, W - M - 24, HAIR, 1)

    facts = [
        ("SCALE", "Hundreds of thousands affected"),
        ("DAMAGE", "Streets flooded, roofs torn off"),
        ("TIMING", "As Thanksgiving weekend begins"),
    ]
    fact_gap = 26
    fact_w = (lead_w - 2 * fact_gap) // 3
    fact_lab_f = F(SANS_BOLD, 9)
    fact_val_f = F(SANS_BOLD, 12)

    for i, (label, value) in enumerate(facts):
        x = lead_x + i * (fact_w + fact_gap)
        if i > 0:
            d.rectangle([x - fact_gap // 2, band_top + 7,
                         x - fact_gap // 2, band_top + 44], fill=HAIR)
        draw_tracked(d, x, band_top + 9, label, fact_lab_f, RED, 1.4)
        d.text((x, band_top + 23), value, font=fact_val_f, fill=INK)

    # Story grid: 2 columns x 3 rows ---------------------------------------
    stories = [
        ("EUROPE  ·  GERMANY  ·  MIGRATION",
         "BBC FINDS GERMAN BOAT DEALER LINKED TO CHANNEL SMUGGLING GANGS",
         "Marvin Reuter is suspected of supplying the gangs; his extradition is contested."),
        ("EUROPE  ·  SPAIN  ·  ENVIRONMENT",
         "DIESEL TANKER CARRYING UP TO 7,000 TONNES CAPSIZES NEAR IBIZA",
         "One person was killed and Spain is assessing environmental damage."),
        ("EUROPE  ·  FRANCE  ·  COURTS",
         "DEPARDIEU TO FACE TRIAL IN PARIS OVER 2018 RAPE ALLEGATION",
         "The actor is accused by actress Charlotte Arnould; a trial is now ordered."),
        ("MIDDLE EAST  ·  KUWAIT  ·  SECURITY",
         "TWO ITALIANS KILLED IN KUWAIT STRIKE AS IRAN DENIES ROLE",
         "The technicians worked for Germany's Rheinmetall, reports say."),
        ("AFRICA  ·  HEALTH  ·  HIV",
         "CHEAPER TWICE-YEARLY HIV JAB REACHES AFRICA",
         "The lenacapavir injection brings hope of protection for millions."),
        ("ASIA  ·  MYANMAR  ·  JUSTICE",
         "MYANMAR REFUSES TO COMPLY WITH PARTS OF ICJ GENOCIDE RULING",
         "The UN court's order concerns the Rohingya; Myanmar will not follow it in full."),
    ]

    grid_top = 462
    grid_bottom = 826
    col_gap = 40
    col_w = (CONTENT_W - col_gap) // 2
    col_x = [M, M + col_w + col_gap]
    rows = 3
    row_h = (grid_bottom - grid_top) // rows

    s_lab_f = F(SANS_BOLD, 10)
    s_deck_f = F(SERIF, 14)

    for idx, (label, headline, deck_text) in enumerate(stories):
        col = idx % 2
        row = idx // 2
        x = col_x[col]
        top = grid_top + row * row_h

        h_f, h_lines, h_size = fit_headline(
            d, headline, SERIF_BOLD, col_w, 2, 23, 17
        )
        h_lh = int(h_size * 1.1)
        body_lines = wrap(d, deck_text, s_deck_f, col_w)

        block_h = 14 + len(h_lines) * h_lh + 6 + len(body_lines) * 17
        y = top + max(2, (row_h - 10 - block_h) // 2)

        draw_tracked(d, x, y, label, s_lab_f, RED, 1.3)
        y += 15

        for line in h_lines:
            d.text((x, y), line, font=h_f, fill=INK)
            y += h_lh
        y += 6

        for line in body_lines:
            d.text((x, y), line, font=s_deck_f, fill=GREY)
            y += 17

    # Grid separators are drawn over the gaps, between the panels.
    for row in range(1, rows):
        y = grid_top + row * row_h - 5
        rule(d, M, y, W - M, HAIR, 1)
    divider_x = M + col_w + col_gap // 2
    d.rectangle([divider_x, grid_top + 3, divider_x, grid_bottom - 6], fill=HAIR)

    # Briefs ----------------------------------------------------------------
    strip_top = 838
    rule(d, M, strip_top, W - M, INK, 2)

    brief_head_f = F(SANS_BOLD, 9)
    draw_tracked(d, M, strip_top + 7, "ALSO ON 26 NOVEMBER 2026", brief_head_f, RED, 1.6)
    right_head = "WORLD IN BRIEF"
    draw_tracked(
        d,
        W - M - tracked_w(d, right_head, brief_head_f, 1.6),
        strip_top + 7,
        right_head,
        brief_head_f,
        GREY,
        1.6,
    )

    briefs = [
        ("THAILAND", "Bangkok oil refinery explosion injures nine, three critically."),
        ("EGYPT", "Motorist arrested over a tanker crash that killed 31 people."),
        ("EUROPE", "UK and EU publish a treaty with a 10-year termination clause."),
        ("SPACE", "Musk's plan for a million SpaceX data satellites is approved."),
        ("MARKETS", "Shares trade mixed as storm damage and energy costs are weighed."),
        ("INDONESIA", "Illegal gold mine flood kills 13, with 13 still missing."),
    ]
    b_cols = 3
    b_rows = 2
    b_gap = 20
    b_w = (CONTENT_W - (b_cols - 1) * b_gap) // b_cols
    b_top = strip_top + 26
    b_h = 48
    b_lab_f = F(SANS_BOLD, 9)
    b_f = F(SERIF, 12)

    for i, (label, text) in enumerate(briefs):
        col = i % b_cols
        row = i // b_cols
        x = M + col * (b_w + b_gap)
        y = b_top + row * b_h

        if row > 0:
            rule(d, x, y - 7, x + b_w, HAIR, 1)
        if col > 0:
            d.rectangle([x - b_gap // 2, y - 4,
                         x - b_gap // 2, y + b_h - 14], fill=HAIR)

        draw_tracked(d, x, y, label, b_lab_f, RED, 1.3)
        ty = y + 13
        for line in wrap(d, text, b_f, b_w)[:2]:
            d.text((x, ty), line, font=b_f, fill=INK)
            ty += 14

    # Footer ----------------------------------------------------------------
    rule(d, M, 962, W - M, INK, 2)
    foot_f = F(SANS_BOLD, 9)
    draw_tracked_center(
        d, 971,
        "THE WORLD  ·  THURSDAY 26 NOVEMBER 2026  ·  PAGE 1",
        foot_f, GREY, 1.6,
    )

    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, img.mode, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
