# MK4S Han bitmap font

`han-16-a4.bin` is a bitmap subset of [Noto Sans CJK SC Regular 2.004](https://github.com/notofonts/noto-cjk/blob/Sans2.004/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Regular.otf),
distributed under the [SIL Open Font License](OFL.txt). It covers the BMP
CJK Unified Ideographs and Extension A blocks, CJK symbols and punctuation,
and fullwidth ASCII variants.

To regenerate the resource from the upstream OTF, install Pillow and fontTools:

```sh
python3 src/resources/fonts/generate_han.py NotoSansCJKsc-Regular.otf src/resources/fonts/han-16-a4.bin
```

Each glyph occupies 128 bytes, ordered by code point within each range in
`generate_han.py`. Pixels are stored by row, two 4-bit opacity values per
byte, with the left pixel in the high nibble. A missing glyph has an
all-zero bitmap. The MK4 firmware bundles the glyphs in the external-flash
resource image, and the display uses them when the configured model is MK4S.
Single-line text, including file names, reserves 16 pixels for each fallback
glyph and centers the 16-pixel bitmap vertically. Other glyphs use their
regular font width. The display blends the 16 opacity levels with the
current foreground and background colors.
