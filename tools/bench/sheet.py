"""sheet.py OUT COLUMNS PICTURE...: the pictures side by side, half size, each with its name."""
import sys, os
from PIL import Image, ImageDraw
out, cols, files = sys.argv[1], int(sys.argv[2]), [f for f in sys.argv[3:] if os.path.exists(f)]
w, h = 640, 400
o = Image.new("RGB", (w * cols, h * ((len(files) + cols - 1) // cols)), (255, 0, 255))
d = ImageDraw.Draw(o)
for i, f in enumerate(files):
    x, y = (i % cols) * w, (i // cols) * h
    o.paste(Image.open(f).resize((w, h), Image.LANCZOS), (x, y))
    d.rectangle((x, y + h - 14, x + w, y + h), fill=(255, 255, 0)); d.text((x + 4, y + h - 13), os.path.basename(f), fill=(0, 0, 0))
o.save(out)
