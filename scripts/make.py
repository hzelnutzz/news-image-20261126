#!/usr/bin/env python3
"""Draw the 26 November 2026 front page of THE WORLD as entry.png.

The page is a deterministic 1024x1024 RGB broadsheet: masthead, red date
banner, a lead story with deck and two-column body, six two-column story
panels, and a four-item briefs strip. Only Pillow is used for drawing.

Run from anywhere:
    python3 scripts/make.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = Path("/usr/share/fonts/truetype/liberation")
OUTPUT = ROOT / "entry.png"

CANVAS = 1024
MARGIN = 44
CONTENT_W = CANVAS - 2 * MARGIN
GUTTER = 32
COL_W = (CONTENT_W - GUTTER) // 2
COL_B = MARGIN + COL_W + GUTTER
CENTRE_X = CANVAS // 2

PAPER = (252, 251, 247)
INK = (14, 14, 14)
BODY_INK = (32, 32, 30)
GREY = (92, 90, 84)
RULE = (40, 40, 38)
LIGHT_RULE = (166, 164, 156)
RED = (168, 16, 24)

FONT_FILES = {
    ("serif", "regular"): "LiberationSerif-Regular.ttf",
    ("serif", "bold"): "LiberationSerif-Bold.ttf",
    ("serif", "italic"): "LiberationSerif-Italic.ttf",
    ("sans", "regular"): "LiberationSans-Regular.ttf",
    ("sans", "bold"): "LiberationSans-Bold.ttf",
}

KICKER = "THE GLOBAL EDITION · THURSDAY, NOVEMBER 26, 2026"
MASTHEAD = "THE WORLD"
BANNER_DATE = "26 NOV 2026"

LEAD_LINES = (
    "Severe storms flood US streets",
    "and tear off roofs as Thanksgiving begins",
)
LEAD_DECK = (
    "Hundreds of thousands are affected as the Thanksgiving weekend begins."
)
LEAD_BODY_LEFT = (
    "Severe storms swept across the United States on Thursday,",
    "flooding streets and tearing roofs from buildings.",
)
LEAD_BODY_RIGHT = (
    "Hundreds of thousands of people were affected",
    "as the Thanksgiving weekend began.",
)

PANELS = (
    (
        "EUROPE · FRANCE",
        ("Depardieu to stand trial in Paris", "over 2018 rape allegation"),
        "Charlotte Arnould's complaint sends the actor to a Paris court.",
    ),
    (
        "MIDDLE EAST · KUWAIT",
        ("Two Italians killed in Kuwait", "strike as Iran denies role"),
        "The dead were Rheinmetall technicians, officials said.",
    ),
    (
        "AFRICA · HEALTH",
        ("Cheaper twice-yearly HIV jab", "reaches Africa, near-100% effective"),
        "Lenacapavir, given twice a year, proved close to 100% effective.",
    ),
    (
        "ASIA · MYANMAR",
        ("Myanmar refuses parts of ICJ ruling", "on genocide against Rohingya"),
        "The World Court ordered measures to protect the Rohingya.",
    ),
    (
        "EUROPE · BALEARICS",
        ("Ibiza tanker capsizes with", "up to 7,000 tonnes of diesel"),
        "One person is dead as the spill off the Balearics is assessed.",
    ),
    (
        "ASIA · THAILAND",
        ("Bangkok refinery explosion", "injures nine, three critically"),
        "The blast shook a district north of the Thai capital.",
    ),
)

BRIEFS = (
    (
        "UK–EU",
        ("UK–EU treaty published", "with 10-year termination clause"),
        "The text allows withdrawal after 10 years.",
    ),
    (
        "SPACE",
        ("Musk's million-satellite", "Starmind network approved"),
        "A million SpaceX data satellites cleared.",
    ),
    (
        "CULTURE",
        ("Duran Duran guitarist", "Andy Taylor dies at 65"),
        "The band's founding guitarist was 65.",
    ),
    (
        "EGYPT",
        ("Egypt arrests motorist", "over tanker crash"),
        "The crash killed 31; the driver is held.",
    ),
)

_font_cache = {}


class LayoutError(Exception):
    """Raised when authored copy no longer fits its slot."""


def get_font(family, weight, size):
    key = (family, weight, size)
    if key not in _font_cache:
        path = FONT_DIR / FONT_FILES[(family, weight)]
        _font_cache[key] = ImageFont.truetype(str(path), size)
    return _font_cache[key]


def text_width(draw, text, font, tracking=0.0):
    if not text:
        return 0.0
    width = sum(draw.textlength(char, font=font) for char in text)
    return width + tracking * (len(text) - 1)


def draw_tracked(draw, text, font, x, y, fill, tracking=0.0, align="left"):
    width = text_width(draw, text, font, tracking)
    if align == "center":
        x -= width / 2
    elif align == "right":
        x -= width
    for char in text:
        draw.text((x, y), char, font=font, fill=fill, anchor="la")
        x += draw.textlength(char, font=font) + tracking
    return width


def draw_tracked_in_band(
    draw, text, font, x, band_top, band_height, fill, tracking=0.0, align="left"
):
    bbox = draw.textbbox((0, 0), text, font=font, anchor="la")
    y = band_top + (band_height - (bbox[3] - bbox[1])) / 2 - bbox[1]
    return draw_tracked(draw, text, font, x, y, fill, tracking, align)


def wrap(draw, text, font, max_width):
    lines = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if not current or draw.textlength(candidate, font=font) <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_single(draw, text, family, weight, max_width, max_size, tracking=0.0,
               min_size=8):
    for size in range(max_size, min_size - 1, -1):
        font = get_font(family, weight, size)
        if text_width(draw, text, font, tracking) <= max_width:
            return font, size
    raise LayoutError(f"no size fits {text!r} in {max_width}px")


def fit_lines(draw, lines, family, weight, max_width, max_size, min_size=8):
    for size in range(max_size, min_size - 1, -1):
        font = get_font(family, weight, size)
        if all(draw.textlength(line, font=font) <= max_width for line in lines):
            return font, size
    raise LayoutError(f"no size fits lead lines in {max_width}px")


def draw_lines(draw, lines, font, x, top, max_width, leading, fill, max_lines,
               name):
    if len(lines) > max_lines:
        raise LayoutError(
            f"{name}: {len(lines)} lines, budget {max_lines}: {lines}"
        )
    for index, line in enumerate(lines):
        width = draw.textlength(line, font=font)
        if width > max_width + 0.5:
            raise LayoutError(
                f"{name}: line {line!r} is {width:.1f}px in {max_width}px"
            )
        draw.text((x, top + index * leading), line, font=font, fill=fill,
                  anchor="la")
    return top + len(lines) * leading


def draw_block(draw, text, font, x, top, max_width, leading, fill, max_lines,
               name):
    lines = wrap(draw, text, font, max_width)
    bottom = draw_lines(draw, lines, font, x, top, max_width, leading, fill,
                        max_lines, name)
    return bottom, lines


def diamond(draw, cx, cy, radius, fill):
    draw.polygon(
        [(cx, cy - radius), (cx + radius, cy), (cx, cy + radius),
         (cx - radius, cy)],
        fill=fill,
    )


def rule(draw, top, height=1, color=RULE):
    draw.rectangle(
        [MARGIN, top, CANVAS - MARGIN - 1, top + height - 1], fill=color
    )


def build():
    image = Image.new("RGB", (CANVAS, CANVAS), PAPER)
    draw = ImageDraw.Draw(image)

    # Top rule and kicker line.
    rule(draw, 26)
    kicker_font = get_font("sans", "regular", 11)
    draw_tracked_in_band(
        draw, KICKER, kicker_font, CENTRE_X, 34, 16, GREY,
        tracking=1.7, align="center",
    )

    # Masthead, centred optically in its band.
    masthead_font, masthead_size = fit_single(
        draw, MASTHEAD, "serif", "bold", 880, 126, tracking=4.5
    )
    masthead_bbox = draw.textbbox((0, 0), MASTHEAD, font=masthead_font,
                                  anchor="la")
    masthead_top = 102 - (masthead_bbox[1] + masthead_bbox[3]) / 2
    draw_tracked(
        draw, MASTHEAD, masthead_font, CENTRE_X, masthead_top, INK,
        tracking=4.5, align="center",
    )
    diamond(draw, MARGIN + 10, 102, 5, RED)
    diamond(draw, CANVAS - MARGIN - 10, 102, 5, RED)

    # Thick/thin rules and the red date banner.
    rule(draw, 158, height=4, color=INK)
    rule(draw, 168)
    draw.rectangle(
        [MARGIN, 178, CANVAS - MARGIN - 1, 211], fill=RED
    )
    banner_date_font = get_font("sans", "bold", 16)
    draw_tracked_in_band(
        draw, BANNER_DATE, banner_date_font, MARGIN + 14, 178, 34, PAPER,
        tracking=2.0,
    )
    banner_center_font = get_font("sans", "bold", 9)
    draw_tracked_in_band(
        draw, "THE GLOBAL EDITION", banner_center_font, CENTRE_X, 178, 34,
        PAPER, tracking=2.2, align="center",
    )
    draw_tracked_in_band(
        draw, "THURSDAY · WORLD NEWS", banner_center_font,
        CANVAS - MARGIN - 14, 178, 34, PAPER, tracking=1.4, align="right",
    )
    for divider_x in (262, 762):
        draw.rectangle(
            [divider_x, 187, divider_x, 202], fill=PAPER
        )

    # Lead story label row.
    draw.rectangle([MARGIN, 226, MARGIN + 5, 231], fill=RED)
    label_font = get_font("sans", "bold", 10)
    draw_tracked(
        draw, "LEAD STORY", label_font, MARGIN + 12, 222, RED, tracking=2.0
    )
    side_font = get_font("sans", "regular", 8)
    draw_tracked(
        draw, "UNITED STATES · SEVERE STORMS", side_font, CANVAS - MARGIN,
        224, GREY, tracking=1.2, align="right",
    )

    # Lead headline, deck and body.
    lead_font, lead_size = fit_lines(
        draw, LEAD_LINES, "serif", "bold", CONTENT_W, 50
    )
    lead_leading = round(lead_size * 1.12)
    headline_bottom = draw_lines(
        draw, LEAD_LINES, lead_font, MARGIN, 242, CONTENT_W, lead_leading,
        INK, 2, "lead headline",
    )

    deck_font, deck_size = fit_single(
        draw, LEAD_DECK, "serif", "italic", 920, 19, min_size=14
    )
    deck_top = headline_bottom + 4
    draw.text((MARGIN + 2, deck_top), LEAD_DECK, font=deck_font,
              fill=(58, 58, 54), anchor="la")

    body_top = deck_top + 30
    body_font = get_font("serif", "regular", 13)
    body_leading = 18
    body_left_bottom = draw_lines(
        draw, LEAD_BODY_LEFT, body_font, MARGIN, body_top, COL_W,
        body_leading, BODY_INK, 2, "lead body left",
    )
    body_right_bottom = draw_lines(
        draw, LEAD_BODY_RIGHT, body_font, COL_B, body_top, COL_W,
        body_leading, BODY_INK, 2, "lead body right",
    )
    body_bottom = max(body_left_bottom, body_right_bottom)
    if body_bottom > 446:
        raise LayoutError(f"lead body reaches y={body_bottom}, limit 446")
    draw.rectangle(
        [CENTRE_X, body_top, CENTRE_X, body_bottom - 8], fill=LIGHT_RULE
    )

    # Six story panels: two columns, three rows.
    rule(draw, 452, height=2, color=INK)
    row_tops = (460, 576, 692)
    row_height = 116
    panel_label_font = get_font("sans", "bold", 10)
    panel_head_font = get_font("serif", "bold", 22)
    panel_sub_font = get_font("sans", "regular", 11)

    for row_index, top in enumerate(row_tops):
        if row_index:
            rule(draw, top)
        draw.rectangle(
            [CENTRE_X, top + 8, CENTRE_X, top + row_height - 12], fill=RULE
        )
        for column, (section, headline, subline) in enumerate(
            PANELS[row_index * 2:row_index * 2 + 2]
        ):
            x = MARGIN if column == 0 else COL_B
            draw.rectangle([x, top + 6, x + 5, top + 12], fill=RED)
            draw_tracked(
                draw, section, panel_label_font, x + 12, top + 5, RED,
                tracking=1.3,
            )
            head_top = top + 26
            draw_lines(
                draw, headline, panel_head_font, x, head_top, COL_W, 25,
                INK, 2, f"panel {section} headline",
            )
            sub_top = head_top + 50 + 6
            sub_bottom, _ = draw_block(
                draw, subline, panel_sub_font, x, sub_top, COL_W, 15, GREY,
                2, f"panel {section} subline",
            )
            if sub_bottom > top + row_height - 2:
                raise LayoutError(
                    f"panel {section} subline reaches y={sub_bottom}, "
                    f"limit {top + row_height - 2}"
                )
    rule(draw, 808)

    # Briefs strip.
    rule(draw, 820, height=2, color=INK)
    brief_header_font = get_font("sans", "bold", 14)
    draw.rectangle([MARGIN, 830, MARGIN + 7, 838], fill=RED)
    draw_tracked(
        draw, "ALSO ON 26 NOVEMBER 2026", brief_header_font, MARGIN + 14, 826,
        INK, tracking=1.4,
    )
    draw_tracked(
        draw, "FOUR STORIES IN BRIEF", side_font, CANVAS - MARGIN, 831, GREY,
        tracking=1.2, align="right",
    )

    brief_top = 852
    brief_width = 216
    brief_step = 240
    brief_kicker_font = get_font("sans", "bold", 9)
    brief_title_font = get_font("sans", "bold", 12)
    brief_body_font = get_font("sans", "regular", 10)

    for index, (tag, title, detail) in enumerate(BRIEFS):
        x = MARGIN + index * brief_step
        if index:
            divider_x = x - 12
            draw.rectangle(
                [divider_x, brief_top, divider_x, 934], fill=LIGHT_RULE
            )
        draw_tracked(
            draw, f"{index + 1:02d} · {tag}", brief_kicker_font, x, brief_top,
            RED, tracking=1.2,
        )
        title_bottom = draw_lines(
            draw, title, brief_title_font, x, brief_top + 15, brief_width, 15,
            INK, 2, f"brief {tag} title",
        )
        detail_bottom, _ = draw_block(
            draw, detail, brief_body_font, x, title_bottom + 3, brief_width,
            13, GREY, 2, f"brief {tag} detail",
        )
        if detail_bottom > 940:
            raise LayoutError(
                f"brief {tag} reaches y={detail_bottom}, limit 940"
            )

    # Footer.
    rule(draw, 964)
    footer_font = get_font("sans", "regular", 9)
    draw_tracked(
        draw, "THE WORLD · THE GLOBAL EDITION", footer_font, MARGIN, 974, GREY,
        tracking=1.2,
    )
    draw_tracked(
        draw, "THURSDAY, 26 NOVEMBER 2026", footer_font, CENTRE_X, 974, GREY,
        tracking=1.2, align="center",
    )
    draw_tracked(
        draw, "1", get_font("sans", "bold", 10), CANVAS - MARGIN, 973, INK,
        align="right",
    )

    if image.size != (CANVAS, CANVAS) or image.mode != "RGB":
        raise LayoutError(f"unexpected image mode/size: {image.size} {image.mode}")
    return image


def main():
    image = build()
    image.save(OUTPUT, format="PNG", optimize=True)
    byte_size = OUTPUT.stat().st_size
    if byte_size >= 1024 * 1024:
        raise LayoutError(f"{OUTPUT} is {byte_size} bytes, over 1 MiB")
    print(
        f"wrote {OUTPUT} ({image.width}x{image.height} {image.mode}, "
        f"{byte_size / 1024:.1f} KiB)"
    )


if __name__ == "__main__":
    main()
