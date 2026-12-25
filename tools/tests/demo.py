"""Makes a home folder with made-up files, for looking at the explorer without showing real ones."""
import os, sys, time, random
root = sys.argv[1]
random.seed(4)
now = time.time()
def put(path, size=0, age=0, mode=None):
    p = os.path.join(root, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f: f.truncate(size)
    os.utime(p, (now - age, now - age))
    if mode: os.chmod(p, mode)
def folder(path, age=0):
    p = os.path.join(root, path); os.makedirs(p, exist_ok=True); os.utime(p, (now - age, now - age))
H, D = 3600, 86400
for i in range(1, 38): put(f"Pictures/verano/foto {i}.jpg", random.randint(1_800_000, 6_400_000), 120*D + i*H)
for n, s, a in [("factura luz.pdf", 184_220, 3*D), ("contrato piso.pdf", 1_204_998, 40*D), ("notas.md", 3_120, 2*H), ("presupuesto.ods", 48_211, 9*D), ("receta croquetas.txt", 1_002, 200*D), ("plan entrenamiento.docx", 220_100, 12*D)]:
    put("Documents/" + n, s, a)
for n, s, a in [("cachyos-desktop-260118.iso", 2_840_000_000, 6*D), ("node-v26.tar.xz", 31_200_000, 1*D), ("wallpaper rojo.png", 4_820_113, 5*H), ("demo.mp4", 182_400_211, 2*D), ("tema.flac", 38_220_800, 15*D), ("instalador.AppImage", 98_220_104, 33*D)]:
    put("Downloads/" + n, s, a, 0o755 if n.endswith("AppImage") else None)
put("Desktop/lista.txt", 311, 4*D)
put("Music/disco/01 intro.mp3", 4_100_000, 400*D)
put("Videos/viaje.mkv", 1_320_400_000, 90*D)
P = "Projects/latido/"
for n, s, a in [("README.md", 5_120, 26*H), ("LICENSE", 1_071, 300*D), ("package.blood", 412, 5*H), ("workspace.blood", 98, 5*H), ("main.blood", 9_231, 600), ("latido.blood", 22_871, 1_500), ("pulso_tests.blood", 6_020, 3*H), ("foto portada.png", 812_331, 8*D), ("sonido corazón.wav", 2_204_100, 8*D), ("datos.json", 91_022, 2*D), ("build.sh", 640, 2*D), ("latido", 1_320_004, 500), ("capturas.zip", 14_200_310, 20*D)]:
    put(P + n, s, a, 0o755 if n in ("build.sh", "latido") else None)
for n, a in [("assets", 8*D), ("docs", 30*D), ("src", 900), (".git", 700), ("pkg", 3*D)]: folder(P + n, a)
put(P + "src/latido.blood", 100, 900)
try: os.symlink("no-existe", os.path.join(root, P, "enlace roto"))
except FileExistsError: pass
put(P + ".gitignore", 40, 90*D)
folder("Projects/explorer", 60); folder("Projects/web personal", 50*D)
folder("Desktop/vacía", 5*D)
put(".bashrc", 900, 500*D)
