import sys, glob, os
from PIL import Image
out = sys.argv[1]; files = sys.argv[2:]
ims = [Image.open(f).convert("RGB") for f in files]
w, h = ims[0].size; cols = 2; rows = (len(ims)+1)//2
sheet = Image.new("RGB", (cols*w+10, rows*h+(rows-1)*10), (90, 90, 90))
for i, im in enumerate(ims): sheet.paste(im, ((i%cols)*(w+10), (i//cols)*(h+10)))
sheet.save(out)
