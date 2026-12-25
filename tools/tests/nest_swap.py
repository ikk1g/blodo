"""Explorer and Dolphin side by side: files go both ways through the clipboard."""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
from nest import *
S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas")
OUT = os.environ["NEST"]
D = "/dev/shm/demo-explorer"
k = kwin(2500, 900)
def drag(p, x, y, x2, y2):
    p.move(x, y); time.sleep(0.05); p.button(0x110, True); time.sleep(0.05)
    for i in range(1, 11):
        p.move(x + (x2 - x) * i / 10, y + (y2 - y) * i / 10); time.sleep(0.02)
    p.button(0x110, False); time.sleep(0.2)
P = D + "/Prueba"
os.makedirs(P + "/carpeta", exist_ok=True)
for n in ["uno dos.txt", "ñandú 100%.txt", "carpeta/dentro.txt"]:
    open(f"{P}/{n}", "w").write(n)
look = lambda d: sorted(os.listdir(f"{D}/{d}"))
try:
    a = app(f"{S}/bin/explorer", args=(f"{D}/Documents",), log="swap.log")
    time.sleep(0.8)
    p = Pretend()
    drag(p, 1250, 70, 620, 70)
    env = dict(os.environ, WAYLAND_DISPLAY=SOCK, HOME=D, QT_QPA_PLATFORM="wayland", XDG_CONFIG_HOME=D + "/.config", XDG_CACHE_HOME=D + "/.cache", XDG_DATA_HOME=D + "/.local/share")
    env.pop("DISPLAY", None)
    d = subprocess.Popen(["dolphin", P], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)
    drag(p, 1250, 175, 1950, 175)
    here = lambda: (p.click(900, 700), time.sleep(0.15))
    there = lambda: (p.click(2200, 640), time.sleep(0.15))
    clip = lambda: {m: t[:200] for m, t in Clipboard().look().items()}
    # From here to Dolphin: copy
    p.click(400, 187); p.key(46, (CTRL,)); time.sleep(0.3)
    print("AQUI COPIA", clip())
    shot(f"{OUT}/swap-1.png")
    there(); p.key(47, (CTRL,)); time.sleep(1.2)
    print("1 copiar aquí, pegar en Dolphin:", look("Prueba"), "| sigue aquí:", "contrato piso.pdf" in look("Documents"))
    # From here to Dolphin: cut
    p.click(400, 217); p.key(45, (CTRL,)); time.sleep(0.3)
    print("AQUI CORTA", clip())
    shot(f"{OUT}/swap-2.png")
    there(); p.key(47, (CTRL,)); time.sleep(1.2)
    print("2 cortar aquí, pegar en Dolphin:", look("Prueba"), "| sigue aquí:", "factura luz.pdf" in look("Documents"))
    shot(f"{OUT}/swap-3.png")
    # From Dolphin to here: copy everything
    there(); p.key(30, (CTRL,)); time.sleep(0.2); p.key(46, (CTRL,)); time.sleep(0.4)
    here(); p.key(47, (CTRL,)); time.sleep(0.8)
    print("3 copiar en Dolphin, pegar aquí:", look("Documents"), "| siguen allí:", len(look("Prueba")))
    shot(f"{OUT}/swap-4.png")
    # From Dolphin to here: cut everything
    there(); p.key(30, (CTRL,)); time.sleep(0.2); p.key(45, (CTRL,)); time.sleep(0.4)
    here(); p.key(47, (CTRL,)); time.sleep(0.8)
    print("4 cortar en Dolphin, pegar aquí:", look("Documents"), "| siguen allí:", look("Prueba"))
    shot(f"{OUT}/swap-5.png")
    d.terminate(); d.wait(5)
    a.terminate(); a.wait(3)
finally:
    k.terminate(); k.wait(5)
