
# font

Mimesia Hearts is a colour font that maps the Mimesia logo to Unicode heart characters and emoji. The TrueType font uses COLR and CPAL tables to assign a different colour to each heart.

## Build

With Python and FontTools installed, run:

```sh
python tools/generate-font.py
```

The script generates `dist/MimesiaHearts-Regular.ttf`. Open `tools/font-demo.html` in a browser to view the generated glyphs.
