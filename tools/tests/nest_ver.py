"""Looking at things with the space bar in a real window: what shows, how long it takes, that a picture is drawn
dot by dot with the scale it is given (1, 1.5, 2), and that going through many does not pile up memory."""
import os, re, shutil, sys, time, zipfile
sys.path.insert(0, os.path.dirname(__file__))
from nest import *
S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas"); OUT = os.environ["NEST"]; W = f"/dev/shm/prueba-ver{os.environ.get('N', '')}"
SCALE = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
MANY = 40
bad = 0
def check(what, ok, more=""):
    global bad; bad += not ok; print("  ", "bien" if ok else "MAL ", what, "" if ok else more, flush=True)
shutil.rmtree(W, ignore_errors=True); os.makedirs(W + "/a carpeta"); os.makedirs(W + "/fotos")
for n in range(3): open(f"{W}/a carpeta/cosa {n}", "w").write("x" * n)
# Stripes one dot wide: anything but dot by dot turns them grey.
stripes = Image.new("RGB", (301, 201)); stripes.putdata([(255, 255, 255) if (x + y) % 2 else (0, 0, 0) for y in range(201) for x in range(301)]); stripes.save(W + "/b rayas.png")
# Held on its side: what is on the left in the file is above.
side = Image.new("RGB", (3000, 2000), (200, 30, 60)); side.paste((30, 60, 200), (1500, 0, 3000, 2000)); exif = Image.Exif(); exif[0x0112] = 6; side.save(W + "/c girada.jpg", quality=90, exif=exif)
open(W + "/d codigo.py", "w").write("import sys\n" + "".join(f"print('línea {n}')\n" for n in range(500)))
with zipfile.ZipFile(W + "/e todo.zip", "w") as z: [z.writestr(f"dir/uno {n}", "x" * n) for n in range(5)]
noise = Image.effect_noise((4000, 3000), 40).convert("RGB")
noise.save(W + "/fotos/foto 0.jpg", quality=88)
for n in range(1, MANY): shutil.copy(W + "/fotos/foto 0.jpg", f"{W}/fotos/foto {n}.jpg")
size = os.path.getsize(W + "/fotos/foto 0.jpg")
k = kwin(scale=SCALE)
LOG = OUT + "/ver.log"
def seen(): return [m.groups() for m in re.finditer(r"^(\S+ \S+) to look at (.*?): (.*)$", open(LOG).read(), re.M)]
def last(name, end=3.0):
    """What the card says that it has, once it is about `name`."""
    until = time.time() + end
    while time.time() < until:
        got = seen()
        if got and got[-1][1].endswith("/" + name): return got[-1]
        time.sleep(0.01)
    return seen()[-1:] and seen()[-1]
def view(name): return shot(f"{OUT}/ver-{name}.png")
def dot(im, x, y): return im.getpixel((int((X0 + x) * SCALE), int((Y0 + y) * SCALE)))
near = lambda a, b, d=8: all(abs(i - j) <= d for i, j in zip(a, b))
try:
    a = app(f"{S}/bin/explorer", args=(W,), log="ver.log", home=W); time.sleep(0.8); p = Pretend(); p.move(700, 700); time.sleep(0.1)
    im = view("0")
    # Where the window is: its dark list, under its title bar.
    X0, Y0 = 50, 64
    paper = dot(im, 700, 700); click = lambda x, y: p.click(X0 + x, Y0 + y)
    check("hay lista", paper == (10, 10, 10), paper)
    click(500, 88 + 15); p.key(57)
    got = last("a carpeta"); check("una carpeta", got and got[2] == "3 names in a folder", got); view("1")
    p.key(DOWN); got = last("fotos"); check("la siguiente", got and got[2] == f"{MANY} names in a folder", got)
    p.key(DOWN); got = last("b rayas.png"); check("una imagen pequeña, a su tamaño", got and got[2] == "a picture of 301x201 as 301x201", got); print("     al pasar:", got[0])
    time.sleep(0.15); im = view("2")
    # The whole row of dots in the middle of the card.
    y = int((Y0 + 28 + 50 + (704 - 80) / 2) * SCALE); mid = int((X0 + 590) * SCALE)
    row = [im.getpixel((x, y))[0] for x in range(mid - 70, mid + 70)]
    # With a scale and a half the desktop itself makes the window smaller.
    if SCALE == int(SCALE): check("punto por punto", set(row) == {0, 255} and all(row[i] != row[i + 1] for i in range(len(row) - 1)), sorted(set(row))[:12])
    p.key(DOWN); got = last("c girada.jpg"); dots = 592 * int(SCALE + 0.9); check("una foto girada, con todos los puntos de la pantalla", got and got[2] == f"a picture of 2000x3000 as {round(dots * 2 / 3)}x{dots}", got); print("     al pasar:", got[0])
    time.sleep(0.15); im = view("3"); up, down = dot(im, 590, 28 + 50 + 60), dot(im, 590, 702 - 60)
    check("arriba lo de la izquierda", near(up, (200, 30, 60)) and near(down, (30, 60, 200)), (up, down))
    p.key(DOWN); got = last("d codigo.py"); check("un texto", got and got[2] == "501 lines of code", got)
    time.sleep(0.15); im = view("4"); p.move(X0 + 590, Y0 + 400); p.wheel(90); time.sleep(0.6); check("la rueda lo mueve", view("5").tobytes() != im.tobytes())
    p.key(HOME); time.sleep(0.6); check("y vuelve al principio", view("6").tobytes() == im.tobytes())
    click(1077, 53); got = last("e todo.zip"); check("un zip, con el botón de seguir", got and got[2] == "5 names in an archive", got); view("7")
    click(1043, 53); got = last("d codigo.py"); check("y el de volver", bool(got), got)
    # After a click on a button the keys are still for the card.
    p.key(57); time.sleep(0.2); shut = view("8"); check("espacio la cierra", dot(shut, 700, 60) != dot(im, 700, 60) and dot(shut, 700, 700) == paper)
    for how, what in ((lambda: p.key(ESC), "escape"), (lambda: click(1111, 53), "la equis"), (lambda: click(20, 400), "pulsar fuera"), (lambda: p.key(61), "f3")):
        p.key(61); time.sleep(0.2); there = dot(view("9"), 700, 60) == dot(im, 700, 60); how(); time.sleep(0.2)
        check(f"{what} la cierra", there and view("9").tobytes() == shut.tobytes(), there)
    # A window of another size: the picture is made again for it.
    click(500, 88 + 30 * 3 + 15); p.key(57); before = last("c girada.jpg"); n = len(seen()); p.click(X0 + 590, Y0 - 14, times=2)
    end = time.time() + 3
    while len(seen()) == n and time.time() < end: time.sleep(0.02)
    after = seen()[-1]; check("al agrandar la ventana se hace otra vez, más grande", len(seen()) > n and int(after[2].split("x")[-1]) > int(before[2].split("x")[-1]), (before, after)); view("10")
    p.click(X0 + 590, 14, times=2); time.sleep(0.4); p.key(ESC)
    # Folders open with enter, and many large photos go by.
    click(500, 88 + 30 + 15); p.key(57); last("fotos"); p.key(ENTER); time.sleep(0.4); click(500, 88 + 15); p.key(57)
    got = last("foto 0.jpg"); check(f"una foto de 12 millones de puntos y {size / 1e6:.1f} MB", got and got[2].startswith("a picture of 4000x3000 as "), got); print("     la primera:", got[0])
    time.sleep(0.6); p.key(DOWN); got = last("foto 1.jpg"); print("     la siguiente, leída antes:", got[0]); check("la siguiente está al momento", got[0].endswith("µs") or got[0].endswith("us") or float(got[0].split()[0].replace(",", ".")) < 20, got)
    memory = lambda: int(re.search(r"VmRSS:\s+(\d+)", open(f"/proc/{a.pid}/status").read()).group(1)) // 1024
    first = memory()
    for turn in range(3):
        for n in range(MANY): p.key(DOWN); time.sleep(0.012)
        t = time.time(); got = last(f"foto {MANY - 1}.jpg"); print(f"     al soltar la flecha tras {MANY}: {(time.time() - t) * 1000:.0f} ms ({got[0]}), {memory()} MB")
        check("se ve la última", got and got[1].endswith(f"foto {MANY - 1}.jpg"), got)
        for n in range(MANY): p.key(UP); time.sleep(0.012)
        last("foto 0.jpg")
    time.sleep(0.5); check("no acumula memoria", memory() < first + 150, (first, memory()))
    p.key(ESC); time.sleep(0.3); print(f"     cerrada: {memory()} MB")
    check("sigue viva", a.poll() is None); a.terminate(); a.wait(3)
finally:
    k.terminate(); k.wait(5); shutil.rmtree(W)
print("TODO BIEN" if not bad else f"{bad} FALLOS"); print(open(LOG).read()[-200:])
sys.exit(bad > 0)
