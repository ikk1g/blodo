"""Tabs in a real window: the keys, the mouse, what each one remembers, that the keyboard is always for the list
afterwards, how long it takes to go from one large folder to another, and that they come back the next time."""
import os, re, shutil, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from nest import *
S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas"); OUT = os.environ["NEST"]; W = f"/dev/shm/prueba-pestanas{os.environ.get('N', '')}"
MANY = 20_000
bad = 0
def check(what, ok, more=""):
    global bad; bad += not ok; print("  ", "bien" if ok else "MAL ", what, "" if ok else more, flush=True)
shutil.rmtree(W, ignore_errors=True)
for d in ("a uno", "b dos", "c tres", "Documents", ".config/explorer"): os.makedirs(f"{W}/{d}")
for d, names in (("a uno", ("pera", "piña", "uva")), ("b dos", ("lunes", "martes")), ("c tres", ("rojo",)), ("Documents", ("carta",))):
    for n in names: open(f"{W}/{d}/{n}.txt", "w").write(n)
for k in (1, 2):
    os.makedirs(f"{W}/c tres/grande {k}")
    for n in range(MANY): open(f"{W}/c tres/grande {k}/f{n}", "w").close()
LOG = OUT + "/pestanas.log"
def shown(): return [m.groups() for m in re.finditer(r"^(\S+ \S+) to show (\d+) items of (.*?)(?:, remembered)?$", open(LOG).read(), re.M)]
def looked(): return re.findall(r"to look at (.*?): ", open(LOG).read())
def last(path, since=0, end=3.0):
    """The last folder shown, once it is `path`."""
    until = time.time() + end
    while time.time() < until:
        got = shown()
        if len(got) > since and got[-1][2] == path: return got[-1]
        time.sleep(0.005)
    return None
def millis(t): n, u = t.replace(",", ".").split(); return float(n) * {"µs": 0.001, "us": 0.001, "ms": 1, "s": 1000}[u]
X0, Y0, SIDE, Y = 50, 64, 212, 72
LINE, BLOOD, WIDE = (38, 34, 32), (222, 28, 58), 210
near = lambda a, b, d=10: all(abs(i - j) <= d for i, j in zip(a, b))
def strip():
    """How many tabs there are, and which one is on screen, with room for all."""
    im = shot(OUT + "/pestanas.png"); at = lambda x, y: im.getpixel((X0 + x, Y0 + y)); n = 0
    global LINE
    LINE = at(600, 55)
    while n < 4 and at(SIDE + WIDE * (n + 1) - 1, Y) == LINE: n += 1
    on = [i for i in range(n) if at(SIDE + WIDE * i + 60, 56)[0] > 150]
    return n, on[0] if len(on) == 1 else None
k = kwin()
def start(*args):
    a = app(f"{S}/bin/explorer", args=args, log="pestanas.log", home=W); time.sleep(0.7); return a
try:
    a = start(W); p = Pretend(); p.move(700, 700); time.sleep(0.1)
    click = lambda x, y, **m: (p.click(X0 + x, Y0 + y, **m), time.sleep(0.12))
    key = lambda c, *m: (p.key(c, m), time.sleep(0.12))
    row = lambda n: 88 + 30 * n + 15
    MID, T, WW = 0x112, 20, 17
    first = shot(OUT + "/pestanas-0.png")
    check("sin pestañas no hay tira", last(W) is not None and strip()[0] == 0, strip())
    key(T, CTRL); check("ctrl t abre otra con la misma carpeta", strip() == (2, 1), strip())
    key(DOWN); key(ENTER); check("y entra en otro sitio", last(W + "/a uno"), shown()[-1:])
    n = len(shown()); key(TAB, CTRL); check("ctrl tab va a la otra", last(W, n) and strip() == (2, 0), (shown()[n:], strip()))
    n = len(shown()); key(TAB, CTRL, SHIFT); check("ctrl mayúsculas tab vuelve", last(W + "/a uno", n) and strip() == (2, 1), (shown()[n:], strip()))
    n = len(shown()); key(2, CTRL); one = last(W, n); key(3, CTRL); two = last(W + "/a uno", n + 1); key(2, CTRL); key(10, CTRL); check("ctrl 1, ctrl 2 y ctrl 9", one and two and strip() == (2, 1), (one, two, strip()))
    # With the mouse, and the keyboard is for the list right after.
    n = len(shown()); click(SIDE + 60, Y); check("pulsar en la primera", last(W, n) and strip() == (2, 0), shown()[n:])
    n = len(shown()); click(SIDE + WIDE + 60, Y); check("pulsar en la segunda", last(W + "/a uno", n), shown()[n:])
    m = len(looked()); key(DOWN); key(57); time.sleep(0.15); check("el teclado es de la lista", looked()[m:] == [W + "/a uno/pera.txt"], looked()[m:]); key(ESC)
    click(SIDE + WIDE + 60, Y); m = len(looked()); key(DOWN); key(57); time.sleep(0.15); check("también al pulsar la que ya está", looked()[m:] == [W + "/a uno/piña.txt"], looked()[m:]); key(ESC)
    # A filter being written stays in its tab. The caret of the field is left out.
    body = lambda im: im.crop((X0 + SIDE, Y0 + 34 + 56, X0 + 1180, Y0 + 760)).tobytes()
    p.write("p"); time.sleep(0.2); mine = shot(OUT + "/pestanas-1.png"); key(T, CTRL); there = strip(); other = shot(OUT + "/pestanas-2.png"); key(WW, CTRL)
    check("ctrl t mientras se filtra", there == (3, 2) and body(other) != body(mine), there)
    back = shot(OUT + "/pestanas-3.png"); check("al cerrarla vuelve el filtro y lo elegido", strip() == (2, 1) and body(back) == body(mine), strip())
    key(ESC); key(ESC)
    # A name being written is taken when another tab is opened.
    key(DOWN); key(60); p.write("kiwi"); key(T, CTRL); time.sleep(0.2); check("un nombre a medias se guarda", "kiwi.txt" in os.listdir(W + "/a uno") or "kiwi" in os.listdir(W + "/a uno"), os.listdir(W + "/a uno")); key(WW, CTRL)
    # The middle button opens behind.
    key(2, CTRL); n = len(shown()); click(SIDE + 200, 34 + row(1), code=MID); check("botón del medio en la lista: detrás", strip() == (3, 0) and len(shown()) == n, (strip(), shown()[n:]))
    n = len(shown()); key(10, CTRL); got = last(W + "/b dos", n); check("y ya está leída", got and millis(got[0]) < 5, got)
    click(60, 56 + 10 + 32 + 16, code=MID); check("en la barra lateral", strip() == (4, 2), strip()); n = len(shown()); key(10, CTRL); check("la carpeta que era", last(W + "/Documents", n), shown()[n:])
    click(SIDE + 3 * WIDE + 60, Y, code=MID); check("en una pestaña la cierra", strip() == (3, 2), strip())
    click(SIDE + 2 * WIDE + 191, Y); check("y la equis", strip() == (2, 1), strip())
    click(SIDE + 2 * WIDE + 17, Y); check("el más abre otra", strip() == (3, 2), strip())
    n = len(shown()); key(T, CTRL, SHIFT); there = last(W + "/b dos", n); key(T, CTRL, SHIFT)
    check("ctrl mayúsculas t recupera las cerradas", there and last(W + "/Documents", n), shown()[n:])
    # Many of them.
    for _ in range(30): p.key(T, (CTRL,)); time.sleep(0.01)
    time.sleep(0.4); red = lambda: next((x for x in range(SIDE, 1180) if im.getpixel((X0 + x, Y0 + 56))[0] > 150), None); memory = lambda: int(re.search(r"VmRSS:\s+(\d+)", open(f"/proc/{a.pid}/status").read()).group(1)) // 1024
    im = shot(OUT + "/pestanas-muchas.png"); end = red(); click(SIDE + 17, Y); im = shot(OUT + "/pestanas-muchas-2.png"); check("la flecha lleva a las que no caben", (end, red()) == (966, 678), (end, red())); print(f"     con 35 abiertas: {memory()} MB")
    for _ in range(34): p.key(WW, (CTRL,)); time.sleep(0.01)
    time.sleep(0.4); check("cerrarlas todas menos una", strip()[0] == 0 and a.poll() is None, strip())
    # From one large folder to another.
    key(38, CTRL); p.write("~/c tres/grande 1"); key(ENTER); last(W + "/c tres/grande 1"); key(T, CTRL); key(38, CTRL); p.write("~/c tres/grande 2"); key(ENTER); check("dos carpetas enormes", last(W + "/c tres/grande 2"), shown()[-2:])
    time.sleep(1.0); start_at = memory(); times = []
    for i in range(60):
        n = len(shown()); p.key(TAB, (CTRL,)); got = last(f"{W}/c tres/grande {i % 2 + 1}", n)
        if not got: check("cambia", False, shown()[n:]); break
        times.append(millis(got[0])); time.sleep(0.05)
    times.sort(); print(f"     cambiar entre dos carpetas de {MANY}: {times[len(times) // 2]:.1f} ms, la peor {times[-1]:.1f} ms; {start_at} -> {memory()} MB")
    check("cambiar es al momento", times and times[len(times) // 2] < 16, times[-3:]); check("no acumula memoria", memory() < start_at + 40, (start_at, memory()))
    key(WW, CTRL); check("queda una", a.poll() is None); p.key(WW, (CTRL,)); time.sleep(0.5); check("cerrar la última cierra la ventana", a.poll() == 0, a.poll())
    # The next time.
    open(f"{W}/.config/explorer/settings.conf", "w").write("start = last\n")
    a = start(); key(T, CTRL); key(38, CTRL); p.write("~/b dos"); key(ENTER); key(T, CTRL); key(38, CTRL); p.write("~/a uno"); key(ENTER); key(3, CTRL); was = strip(); p.click(X0 + 1166, Y0 - 14); time.sleep(0.5)
    check("se cierra con tres", was == (3, 1) and a.poll() == 0, (was, a.poll())); print("    ", open(f"{W}/.config/explorer/settings.conf").read().replace("\n", " · "))
    a = start(); check("y vuelve con las tres", strip() == (3, 1) and shown()[-1][2] == W + "/b dos", (strip(), shown())); n = len(shown()); key(4, CTRL); check("cada una con su carpeta", last(W + "/a uno", n), shown()[n:])
    a.terminate(); a.wait(3)
    a = start(W + "/c tres"); check("con una carpeta dada, solo esa", strip()[0] == 0 and shown()[-1][2] == W + "/c tres", (strip(), shown())); a.terminate(); a.wait(3)
finally:
    k.terminate(); k.wait(5); shutil.rmtree(W)
print("TODO BIEN" if not bad else f"{bad} FALLOS"); sys.exit(bad > 0)
