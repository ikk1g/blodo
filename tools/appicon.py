#!/usr/bin/env python3
"""Draws the program's own icon: the same drop as the folders', for the title bar and the menu.

    python3 tools/appicon.py app/assets

Writes `icono.png` (256 px, for a .desktop file) and `icono.argb`, which the window hands to the
desktop: for each size, four bytes with the side and then its pixels, blue first, with the alpha
already multiplied in.
"""
import struct
import sys

from PIL import Image, ImageDraw

from icons import drop, halftone

INK, SHINE = (220, 31, 58), (255, 122, 138)
DEEP = (120, 12, 30)
SIZES = (16, 22, 24, 32, 48, 64, 128)
FINE = 8  # samples across a pixel


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def smooth(side):
    """Dots would be smaller than a pixel here, so the light is painted as it is."""
    out = Image.new("RGBA", (side, side))
    for y in range(side):
        for x in range(side):
            total, hits = [0.0, 0.0, 0.0], 0
            for j in range(FINE):
                for i in range(FINE):
                    hit = drop(2 * (x + (i + 0.5) / FINE) / side - 1, 2 * (y + (j + 0.5) / FINE) / side - 1)
                    if hit is None:
                        continue
                    light, spec = hit
                    c = mix(mix(DEEP, INK, light * 1.25), SHINE, spec * 1.2)
                    total = [a + b for a, b in zip(total, c)]
                    hits += 1
            if hits:
                out.putpixel((x, y), tuple(round(a / hits) for a in total) + (round(255 * hits / FINE ** 2),))
    return out


def dotted(side, steps):
    """The halftone, over the drop's own dark shape so it also reads on a light menu."""
    big = side * FINE
    out = Image.new("RGBA", (big, big))
    pen = ImageDraw.Draw(out)
    row = big / 256
    for k in range(256):
        v = 2 * (k + 0.5) / 256 - 1
        wide = [u / 512 for u in range(-512, 513) if drop(u / 512, v) is not None]
        if wide:
            pen.rectangle((big * (wide[0] + 1) / 2, k * row, big * (wide[-1] + 1) / 2, (k + 1) * row - 1), fill=(58, 8, 17, 255))
    ink, shine = halftone(drop, steps)
    for squares, colour in ((ink, INK), (shine, SHINE)):
        for x, y, s in squares:
            box = [c * big / 1000 for c in (x - s / 2, y - s / 2, x + s / 2, y + s / 2)]
            pen.rectangle((round(box[0]), round(box[1]), round(box[2]) - 1, round(box[3]) - 1), fill=colour + (255,))
    return out.resize((side, side), Image.BOX)


def icon(side):
    return smooth(side) if side <= 32 else dotted(side, {48: 24, 64: 21}.get(side, 32))


def premultiplied(im):
    out = bytearray()
    for r, g, b, a in im.getdata():
        out += bytes((b * a // 255, g * a // 255, r * a // 255, a))
    return bytes(out)


if __name__ == "__main__":
    into = sys.argv[1] if len(sys.argv) > 1 else "app/assets"
    icon(256).save(f"{into}/icono.png", optimize=True)
    with open(f"{into}/icono.argb", "wb") as f:
        for side in SIZES:
            f.write(struct.pack("<I", side) + premultiplied(icon(side)))
