#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path


FAMILY_NAME = "Mimesia Hearts"
STYLE_NAME = "Regular"
OUTPUT_TTF = Path(__file__).resolve().parent.parent / "dist" / "mimesia.ttf"
OUTPUT_WOFF = OUTPUT_TTF.with_suffix(".woff")
OUTPUT_WOFF2 = OUTPUT_TTF.with_suffix(".woff2")

# Backwards-compatible alias for older code that imported OUTPUT.
OUTPUT = OUTPUT_TTF

UPM = 1000
ASCENT = 950
DESCENT = -50
ADVANCE = 1000

# Original SVG:
# viewBox="0 0 595.27 595.28"
LOGO_VIEWBOX_W = 595.27
LOGO_VIEWBOX_H = 595.28

LOGO_PATH_D = (
    "M414.73,201.87a129,129,0,0,0-106.42,56V201.72q45.57-4,"
    "68.17-32.61a102.08,102.08,0,0,0,22.59-65q0-38.9-22-63.11"
    "T329.28,16.77q-14.68,0-25.07,8.48T290.77,44.89Q287.72,56,"
    "287.72,80.26V191q-52.44-13.16-52.44-87.71,0-68.83,42.14-79.7"
    "V16.77q-33.75,1.53-55.49,25.45T200.2,103.91q0,41.95,23.93,"
    "68.17t63.59,29.65v57.33A129.11,129.11,0,0,0,51.42,331c0,"
    "71.31,37.52,94.29,129.12,159.12s117.09,96.26,117.09,96.26,"
    "31.11-35.47,117.09-96.31S543.84,402.29,543.84,331A129.12,"
    "129.12,0,0,0,414.73,201.87ZM308.31,78q0-17.92,1-24a19.84,"
    "19.84,0,0,1,5.34-10.58,14.07,14.07,0,0,1,10.58-4.48q17.35,0,"
    "30.22,21.45t12.87,53.1q0,68.64-60.06,77.6Z"
)

# U+2665 gets a normal monochrome outline, so in CSS/web usage it follows
# the surrounding text color (`currentColor`) instead of using COLR/CPAL.
# The emoji hearts get matching color variants.
#
# Note: ❤️ is technically U+2764 + U+FE0F.
# This font maps U+2764, and includes zero-width FE0E/FE0F glyphs
# so the variation selector does not create a missing-glyph box.
HEARTS = [
    (0x2665, "heartSuit", "currentColor", None),            # ♥ BLACK HEART SUIT
    (0x2764, "redHeart", "red", "#e0245e"),                # ❤ / ❤️ RED HEART
    (0x1F9E1, "orangeHeart", "orange", "#ff8c00"),         # 🧡
    (0x1F49B, "yellowHeart", "yellow", "#ffcc00"),         # 💛
    (0x1F49A, "greenHeart", "green", "#2ecc71"),           # 💚
    (0x1F499, "blueHeart", "blue", "#2269ca"),             # 💙
    (0x1F49C, "purpleHeart", "purple", "#8e44ad"),         # 💜
    (0x1F5A4, "blackHeart", "black", "#111111"),           # 🖤
    (0x1F90D, "whiteHeart", "white", "#ffffff"),           # 🤍
    (0x1F90E, "brownHeart", "brown", "#8b4a2b"),           # 🤎
    (0x1FA77, "pinkHeart", "pink", "#ff6fae"),             # 🩷
    (0x1FA75, "lightBlueHeart", "light blue", "#7dd3fc"),  # 🩵
    (0x1FA76, "greyHeart", "grey", "#8f949b"),             # 🩶
]

COLOR_HEARTS = [
    heart
    for heart in HEARTS
    if heart[3] is not None
]


VARIATION_SELECTORS = {
    0xFE0E: "uniFE0E",
    0xFE0F: "uniFE0F",
}


def hex_to_rgba_float(hex_color: str) -> tuple[float, float, float, float]:
    value = hex_color.lstrip("#")

    r = int(value[0:2], 16) / 255
    g = int(value[2:4], 16) / 255
    b = int(value[4:6], 16) / 255

    return r, g, b, 1.0


def empty_glyph():
    return TTGlyphPen(None).glyph()


def build_logo_outline():
    """
    Convert the SVG path to a TrueType quadratic outline.

    SVG coordinates are y-down.
    Font coordinates are y-up.

    The transform scales the original 595-ish square logo into a 1000-unit em box,
    flips it vertically, and keeps it above the baseline.
    """
    scale = min(UPM / LOGO_VIEWBOX_W, UPM / LOGO_VIEWBOX_H)
    x_offset = (ADVANCE - LOGO_VIEWBOX_W * scale) / 2

    transform = (
        scale,
        0,
        0,
        -scale,
        x_offset,
        UPM,
    )

    tt_pen = TTGlyphPen(None)
    qu_pen = Cu2QuPen(tt_pen, max_err=0.8, all_quadratic=True)
    pen = TransformPen(qu_pen, transform)

    parse_path(LOGO_PATH_D, pen)

    return tt_pen.glyph()


def save_font_files(font, output_ttf: Path) -> list[Path]:
    """
    Save the same font as TTF, WOFF, and WOFF2.

    WOFF2 export requires the Brotli Python package, which is normally
    installed with fontTools' WOFF extras.
    """
    output_ttf.parent.mkdir(parents=True, exist_ok=True)

    output_paths = [
        output_ttf,
        output_ttf.with_suffix(".woff"),
        output_ttf.with_suffix(".woff2"),
    ]

    font.flavor = None
    font.save(output_paths[0])

    font.flavor = "woff"
    font.save(output_paths[1])

    try:
        font.flavor = "woff2"
        font.save(output_paths[2])
    except ImportError as exc:
        raise RuntimeError(
            "Could not export WOFF2. Install Brotli support with: "
            "python -m pip install 'fonttools[woff]' brotli"
        ) from exc
    finally:
        font.flavor = None

    return output_paths


def build_font(output: Path) -> list[Path]:
    heart_glyph_names = [glyph_name for _, glyph_name, _, _ in HEARTS]
    selector_glyph_names = list(VARIATION_SELECTORS.values())

    glyph_order = [
        ".notdef",
        "space",
        "logoShape",
        *heart_glyph_names,
        *selector_glyph_names,
    ]

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(glyph_order)

    glyphs = {name: empty_glyph() for name in glyph_order}
    glyphs["logoShape"] = build_logo_outline()

    # U+2665 is intentionally a normal monochrome glyph, not a COLR glyph.
    # Browsers/text engines can therefore paint it with the current text color.
    glyphs["heartSuit"] = build_logo_outline()

    fb.setupGlyf(glyphs)

    metrics = {name: (ADVANCE, 0) for name in glyph_order}
    metrics["space"] = (ADVANCE // 2, 0)

    for selector_name in selector_glyph_names:
        metrics[selector_name] = (0, 0)

    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ASCENT, descent=DESCENT)

    cmap = {
        0x20: "space",
    }

    cmap.update({
        codepoint: glyph_name
        for codepoint, glyph_name, _, _ in HEARTS
    })

    cmap.update(VARIATION_SELECTORS)

    fb.setupCharacterMap(cmap)

    fb.setupOS2(
        sTypoAscender=ASCENT,
        sTypoDescender=DESCENT,
        sTypoLineGap=0,
        usWinAscent=UPM,
        usWinDescent=0,
    )

    fb.setupPost()
    fb.setupMaxp()

    fb.setupNameTable({
        "familyName": FAMILY_NAME,
        "styleName": STYLE_NAME,
        "uniqueFontIdentifier": f"{FAMILY_NAME} {STYLE_NAME}",
        "fullName": f"{FAMILY_NAME} {STYLE_NAME}",
        "psName": "MimesiaHearts-Regular",
        "version": "Version 1.000",
        "manufacturer": "Mimesia",
        "designer": "Mimesia",
        "description": "Color font mapping the Mimesia logo to heart codepoints.",
    })

    font = fb.font

    # One palette. Only explicitly colored emoji hearts are included.
    # The monochrome U+2665 glyph is excluded so it can use currentColor.
    palette = [
        hex_to_rgba_float(hex_color)
        for _, _, _, hex_color in COLOR_HEARTS
    ]

    font["CPAL"] = buildCPAL(
        [palette],
        nameTable=font["name"],
    )

    # COLR v0: every colored emoji glyph is one layer using the same outline,
    # but with a different CPAL palette index.
    #
    # U+2665 / heartSuit is deliberately not listed here. Because it has a
    # normal glyf outline and no COLR layer, it renders as currentColor.
    color_layers = {
        glyph_name: [("logoShape", palette_index)]
        for palette_index, (_, glyph_name, _, _) in enumerate(COLOR_HEARTS)
    }

    font["COLR"] = buildCOLR(color_layers, version=0)

    return save_font_files(font, output)


def main() -> None:
    output_paths = build_font(OUTPUT_TTF)

    print("Wrote:")
    for output_path in output_paths:
        print(f"  {output_path.resolve()}")
    print()
    print("Mapped glyphs:")

    for codepoint, _, label, _ in HEARTS:
        print(f"  U+{codepoint:04X}  {chr(codepoint)}  {label}")


if __name__ == "__main__":
    main()
