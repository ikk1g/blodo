import sys, numpy as np
from PIL import Image
for n in sys.argv[1:]:
    a, b = (np.array(Image.open(f"{n}{s}.png").convert("RGB")) for s in ("-prev", ""))
    d = (a != b).any(axis=2); ys, xs = np.nonzero(d)
    print(n, "differs:", d.sum(), "px", (xs.min(), ys.min(), xs.max(), ys.max()) if d.any() else None)
