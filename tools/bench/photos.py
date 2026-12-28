"""photos.py FOLDER COUNT [WIDTH HEIGHT]: made-up landscape photographs, the same ones every time.
A sky, a sun, a few ranges of hills and some grain, so that they weigh what a photograph weighs."""
import os, random, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image

NAMES = ["Aurora road", "Autumn walk", "Blue hour", "Cabin", "Dunes", "First snow", "Fjord", "Golden hour", "Harbour", "Lake", "Last light", "Mist",
         "Morning run", "North ridge", "Old road", "Pines", "Quiet beach", "Red cliffs", "Summit", "Sunday", "Sunset", "The valley", "Two peaks", "Winter sun"]
# Top of the sky, middle, horizon, and the nearest hill.
SKIES = [((38, 70, 128), (120, 170, 214), (248, 226, 196), (18, 30, 44)), ((58, 26, 74), (214, 84, 92), (255, 190, 120), (30, 12, 34)),
         ((18, 58, 74), (84, 156, 150), (244, 222, 168), (10, 32, 36)), ((92, 156, 200), (186, 220, 232), (252, 244, 226), (34, 60, 66)),
         ((22, 20, 58), (92, 70, 150), (242, 150, 170), (14, 12, 34)), ((214, 120, 84), (246, 176, 112), (255, 232, 180), (70, 28, 30)),
         ((60, 84, 104), (150, 172, 184), (228, 232, 230), (30, 40, 46)), ((16, 34, 40), (40, 110, 92), (190, 230, 160), (8, 20, 22)),
         ((130, 60, 96), (232, 130, 130), (255, 214, 178), (46, 18, 40)), ((44, 104, 150), (140, 200, 210), (255, 240, 200), (20, 50, 44))]


def photo(k, w, h):
    r = random.Random(k * 101 + 7)
    grain = np.random.default_rng(k)
    top, mid, low, near = (np.array(c, np.float32) for c in SKIES[k % len(SKIES)])
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    x = np.linspace(0, 1, w, dtype=np.float32)
    horizon = r.uniform(0.52, 0.66)
    t = np.clip(y / horizon, 0, 1)
    im = np.where(t < 0.55, top + (mid - top) * (t / 0.55), mid + (low - mid) * ((t - 0.55) / 0.45)).astype(np.float32)
    im = np.repeat(im, w, axis=1)
    sx, sy, rad = r.uniform(0.15, 0.85), horizon - r.uniform(0.02, 0.26), r.uniform(0.028, 0.055)
    far = np.sqrt(((x[None, :] - sx) * w / h) ** 2 + (y[:, :, 0] - sy) ** 2)
    glow = np.exp(-(far / 0.22) ** 2)[..., None] * 0.55
    im += (np.array((255, 246, 226), np.float32) - im) * glow
    disc = np.clip((rad - far) * h / 3 + 0.5, 0, 1)[..., None]
    im += (np.array((255, 248, 232), np.float32) - im) * disc
    ranges = r.randint(4, 6)
    for i in range(ranges):
        f = (i + 1) / ranges
        base = horizon + (1 - horizon) * (i / ranges) ** 1.15 - 0.02
        tall = 0.16 * (1 - f * 0.45)
        line = np.zeros(w, np.float32)
        freq, size = r.uniform(1.2, 2.6), tall
        for _ in range(9):
            wave = np.sin(x * freq * 6.2832 + r.uniform(0, 6.2832))
            line += (1 - np.abs(wave)) * size if i < 2 else wave * size * 0.6
            freq *= r.uniform(1.8, 2.3)
            size *= 0.48
        edge = base - line * 0.55
        ink = (low * 0.55 + mid * 0.45) * (1 - f) ** 1.3 + near * (1 - (1 - f) ** 1.3)
        cover = np.clip((y[:, :, 0] - edge[None, :]) * h / 2 + 0.5, 0, 1)[..., None]
        # A little mist at the foot of each range.
        mist = np.clip((y - base) / max(1 - base, 0.05), 0, 1) * (1 - f) * 0.35
        im += (ink + (low - ink) * mist - im) * cover
    im += grain.normal(0, 5.0, (h, w, 1)).astype(np.float32)
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8), "RGB")


def save(job):
    out, k, w, h = job
    name = NAMES[k % len(NAMES)] + ("" if k < len(NAMES) else f" {k // len(NAMES) + 1}")
    photo(k, w, h).save(f"{out}/{name}.jpg", quality=90)


if __name__ == "__main__":
    out, n = sys.argv[1], int(sys.argv[2])
    w, h = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (4000, 3000)
    os.makedirs(out, exist_ok=True)
    with ProcessPoolExecutor(min(6, os.cpu_count())) as pool:
        list(pool.map(save, [(out, k, w, h) for k in range(n)]))
