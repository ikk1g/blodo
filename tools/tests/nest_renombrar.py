"""Bulk rename in a real KDE Wayland window: Replace, Add, Number, conflict blocking, wheel scroll, and Ctrl+Z undo."""
import os, shutil, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from nest import *

S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas")
OUT = os.environ["NEST"]
W = "/dev/shm/prueba-renombrar"
X0, Y0 = 50, 64
SIDE, BAR, HEAD, ROW = 212, 56, 32, 30
WIN_W, WIN_H = 1180, 760
BATCH_W, BATCH_H = 560, 440

row = lambda n: (X0 + SIDE + 120, Y0 + BAR + HEAD + n * ROW + 15)
card = lambda x, y: (X0 + (WIN_W - BATCH_W) / 2 + x, Y0 + (WIN_H - BATCH_H) / 2 + y)

shutil.rmtree(W, ignore_errors=True)
os.makedirs(W + "/casa")
os.makedirs(W + "/fotos")
for i in range(1, 13):
    open(f"{W}/fotos/IMG-{i:02d}.JPG", "w").write(f"img-{i}")
open(f"{W}/fotos/ocupado.txt", "w").write("quieto")

bad = 0
def check(what, ok, more=""):
    global bad
    bad += not ok
    print("  ", "bien" if ok else "MAL ", what, "" if ok else more, flush=True)

k = kwin()
try:
    a = app(f"{S}/bin/explorer", args=(W + "/fotos",), log="renombrar.log", home=W + "/casa", LC_ALL=os.environ.get("TEST_LANG", "es_ES.UTF-8"))
    p = Pretend()
    time.sleep(0.8)
    here = lambda: sorted(os.listdir(W + "/fotos"))

    # Select first 3 images and open bulk rename with F2.
    p.click(*row(0))
    p.key(DOWN, (SHIFT,))
    p.key(DOWN, (SHIFT,))
    p.key(60)  # F2
    time.sleep(0.25)
    # Replace "IMG-" with "viaje-" using Tab to move to the second field.
    p.write("IMG-")
    p.key(15)  # Tab
    p.write("viaje-")
    time.sleep(0.2)
    shot(f"{OUT}/renombrar-reemplazar.png")
    p.key(ENTER)
    time.sleep(0.45)
    check("reemplazar 3 archivos", all(f"viaje-{i:02d}.JPG" in here() for i in range(1, 4)) and "IMG-01.JPG" not in here(), here())

    # Ctrl+Z undoes the whole batch.
    p.key(44, (CTRL,))
    time.sleep(0.45)
    check("ctrl z deshace el lote", all(f"IMG-{i:02d}.JPG" in here() for i in range(1, 4)) and "viaje-01.JPG" not in here(), here())

    # Select all 12 images (rows 0..11, excluding ocupado.txt at row 12) and test scroll + Number mode.
    p.click(*row(0))
    for _ in range(11):
        p.key(DOWN, (SHIFT,))
    p.key(60)  # F2
    time.sleep(0.25)
    # Switch to Number mode via Down twice (Replace -> Add -> Number).
    p.key(DOWN)
    p.key(DOWN)
    time.sleep(0.2)
    p.write("vacaciones-")
    time.sleep(0.15)
    # Scroll inside preview list with mouse wheel.
    p.move(*card(280, 220))
    before_scroll = shot(f"{OUT}/renombrar-numerar-top.png").crop((X0 + 320, Y0 + 290, X0 + 840, Y0 + 490)).tobytes()
    p.wheel(240)
    time.sleep(0.2)
    after_scroll = shot(f"{OUT}/renombrar-numerar-scroll.png").crop((X0 + 320, Y0 + 290, X0 + 840, Y0 + 490)).tobytes()
    check("la lista previa se desplaza con la rueda", before_scroll != after_scroll)

    # Confirm numbering with the mouse button.
    p.click(*card(BATCH_W - 80, BATCH_H - 36))
    time.sleep(0.5)
    expected = [f"vacaciones-{i:02d}.JPG" for i in range(1, 13)] + ["ocupado.txt"]
    check("numerar 12 archivos con el ratón", here() == sorted(expected), here())

    # Undo numbering with Ctrl+Z.
    p.key(44, (CTRL,))
    time.sleep(0.5)
    check("deshacer numeración", here() == sorted([f"IMG-{i:02d}.JPG" for i in range(1, 13)] + ["ocupado.txt"]), here())

    # Conflict check: invalid slash blocks Enter and leaves files untouched.
    p.click(*row(0))
    p.key(DOWN, (SHIFT,))
    p.key(60)  # F2
    time.sleep(0.2)
    p.key(DOWN)  # Add mode
    time.sleep(0.1)
    p.write("bad/")
    time.sleep(0.15)
    shot(f"{OUT}/renombrar-error.png")
    p.key(ENTER)
    time.sleep(0.25)
    # Card must remain open and nothing changed on disk; Esc closes it.
    p.key(ESC)
    time.sleep(0.2)
    check("nombre inválido bloqueado", "IMG-01.JPG" in here() and "IMG-02.JPG" in here(), here())

    check("sigue vivo", a.poll() is None)
    a.terminate()
    a.wait(3)
finally:
    k.terminate()
    k.wait(5)
    shutil.rmtree(W, ignore_errors=True)

print("TODO BIEN" if not bad else f"{bad} FALLOS")
print(open(OUT + "/renombrar.log").read()[-500:])
sys.exit(1 if bad else 0)
