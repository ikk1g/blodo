"""Resizing by the edge, maximizing and a very small window. nest_size.py FOLDER"""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
from nest import *
S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas"); OUT = os.environ["NEST"]
k = kwin()
try:
    a = app(f"{S}/bin/explorer", args=(sys.argv[1],), log="size.log"); time.sleep(0.8)
    p = Pretend()
    def snap(name, wait=0.35): time.sleep(wait); shot(f"{OUT}/size-{name}.png"); print(name, "vivo" if a.poll() is None else "MUERTO")
    def drag(x0, y0, x1, y1, steps=60):
        p.move(x0, y0); time.sleep(0.05); p.button(0x110, True); time.sleep(0.05)
        t = time.time()
        for i in range(1, steps + 1): p.move(x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps); time.sleep(0.008)
        p.button(0x110, False); print("arrastre", round(time.time() - t, 2), "s")
    p.key(DOWN); p.key(DOWN); snap("0")
    # The bottom right corner of a 1180x760 window whose contents start at (50, 64).
    drag(1231, 825, 760, 520); snap("1-pequena")
    drag(761, 521, 330, 300); snap("2-minima")
    p.click(200, 50, times=2); snap("3-maximizada", 0.6)
    p.click(200, 14, times=2); snap("4-vuelve", 0.6)
    a.terminate(); a.wait(3)
finally:
    k.terminate(); k.wait(5)
print(open(OUT + "/size.log").read()[-900:])
