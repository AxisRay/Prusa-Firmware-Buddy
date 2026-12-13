"""Rasterize the 16×16, 4-bit Han glyph resource from Noto Sans CJK SC."""

import argparse
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

# Order and bounds must match read_han_bitmap in display_ex.cpp.
RANGES = ((0x3000, 0x303F), (0x3400, 0x4DBF), (0x4E00, 0x9FFF),
          (0xFF01, 0xFF60))
CELL_SIZE = 16
GLYPH_BYTES = CELL_SIZE * CELL_SIZE // 2


def rasterize(font, character):
    left, top, right, bottom = font.getbbox(character, anchor='ls')
    canvas_width = max(CELL_SIZE, right - left)
    canvas_height = max(CELL_SIZE, bottom - top)
    image = Image.new('L', (canvas_width, canvas_height))

    # Keep the font's side bearings and use a common baseline. Shift only
    # when necessary to fit glyphs with overhanging ink.
    x = round((canvas_width - font.getlength(character)) / 2)
    y = 14
    x = max(-left, min(x, canvas_width - right))
    y = max(-top, min(y, canvas_height - bottom))
    ImageDraw.Draw(image).text((x, y), character, font=font, anchor='ls', fill=255)

    if image.size != (CELL_SIZE, CELL_SIZE):
        image = image.resize((CELL_SIZE, CELL_SIZE), Image.Resampling.LANCZOS)

    alpha = [(pixel * 15 + 127) // 255 for pixel in image.tobytes()]
    return bytes((high << 4) | low for high, low in zip(alpha[::2], alpha[1::2]))


def generate(source, output):
    font = ImageFont.truetype(str(source), CELL_SIZE, layout_engine=ImageFont.Layout.BASIC)
    with TTFont(source) as sfnt:
        cmap = sfnt.getBestCmap()

    blank = bytes(GLYPH_BYTES)
    with output.open('wb') as bitmap:
        for first, last in RANGES:
            for character in range(first, last + 1):
                bitmap.write(rasterize(font, chr(character)) if character in cmap else blank)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    generate(args.source, args.output)
