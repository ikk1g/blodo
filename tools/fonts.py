#!/usr/bin/env python3
"""Trims OpenMono Kinky for the explorer, from https://github.com/anomalyco/openmono:

    python3 tools/fonts.py OPENMONO/fonts/OpenMonoKinky/ttf app/assets

It keeps every letter and accent and drops the ligatures for code. They would draw a file called
`a->b` with an arrow, and FreeType goes through all of them again for each size of text: 24 of the
first 70 milliseconds of the program went there.
"""
import sys

from fontTools import subset

KEEP = ["ccmp", "locl", "mark", "mkmk"]


def trim(source, target):
    options = subset.Options(layout_features=KEEP, hinting=False, glyph_names=False, notdef_outline=True,
                             name_IDs=["*"], name_languages=["*"], prune_unicode_ranges=False, recalc_timestamp=False)
    font = subset.load_font(source, options)
    cut = subset.Subsetter(options)
    cut.populate(unicodes=font.getBestCmap())
    cut.subset(font)
    subset.save_font(font, target, options)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    for weight in ("Regular", "Bold"):
        name = f"OpenMonoKinky-{weight}.ttf"
        trim(f"{sys.argv[1]}/{name}", f"{sys.argv[2]}/{name}")
        print(name)
