"""N files chosen at once in a real window (100,000 by default): copied, pasted, taken back, cut, moved
and thrown away. Tells how long each takes, the memory and the slowest frame."""
import os, shutil, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from nest import *
S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
X0, Y0 = 50, 64
SIDE, BAR, HEAD, ROW = 212, 56, 32, 30
W = "/dev/shm/prueba-seleccion"
shutil.rmtree(W, ignore_errors=True)
os.makedirs(W + "/a"); os.makedirs(W + "/b"); os.makedirs(W + "/casa")
for i in range(N): os.close(os.open(f"{W}/a/un archivo cualquiera {i}.txt", os.O_CREAT | os.O_WRONLY))
log = os.environ["NEST"] + "/seleccion.log"
bad = 0
k = kwin()
try:
    a = app(f"{S}/bin/explorer", args=(W + "/a",), log="seleccion.log", home=W + "/casa")
    p = Pretend(); time.sleep(2.0)
    mem = lambda what: next(int(l.split()[1]) // 1024 for l in open(f"/proc/{a.pid}/status") if l.startswith(what))
    count = lambda d: len(os.listdir(f"{W}/{d}")) if os.path.isdir(f"{W}/{d}") else 0
    trash = "casa/.local/share/Trash/files"

    def wait(what, done, most=20):
        global bad
        t = time.time()
        while time.time() - t < most and not done():
            if a.poll() is not None: break
            time.sleep(0.02)
        ok = done() and a.poll() is None
        bad += not ok
        print(f"  {'bien' if ok else 'MAL '} {what:34} {(time.time() - t) * 1000:6.0f} ms   {mem('VmRSS') if a.poll() is None else 0} MB", flush=True)
        time.sleep(0.7)
    print("al empezar", mem("VmRSS"), "MB")
    p.key(30, (CTRL,)); time.sleep(0.3); p.key(46, (CTRL,)); time.sleep(0.6)      # all, copy
    p.key(LEFT); time.sleep(0.4); p.key(DOWN); time.sleep(0.2); p.key(ENTER); time.sleep(0.5)      # to b
    shot(f"{os.environ['NEST']}/sel-0.png")
    p.key(47, (CTRL,)); wait("copiar y pegar", lambda: count("b") == N)
    shot(f"{os.environ['NEST']}/sel-1.png")
    p.key(44, (CTRL,)); wait("deshacer la copia", lambda: count("b") == 0 and count(trash) == N)
    p.key(LEFT); time.sleep(0.4); p.key(UP); time.sleep(0.2); p.key(ENTER); time.sleep(1.0)        # to a
    p.key(30, (CTRL,)); time.sleep(0.3); p.key(45, (CTRL,)); time.sleep(0.6)      # all, cut
    p.key(LEFT); time.sleep(0.4); p.key(DOWN); time.sleep(0.2); p.key(ENTER); time.sleep(0.5)      # to b
    p.key(47, (CTRL,)); wait("cortar y pegar", lambda: count("b") == N and count("a") == 0)
    p.key(44, (CTRL,)); wait("deshacer el traslado", lambda: count("b") == 0 and count("a") == N)
    p.key(LEFT); time.sleep(0.4); p.key(UP); time.sleep(0.2); p.key(ENTER); time.sleep(1.0)        # to a
    p.key(30, (CTRL,)); time.sleep(0.3)
    p.key(DEL); wait("tirar", lambda: count("a") == 0 and count(trash) == 2 * N)
    p.key(44, (CTRL,)); wait("deshacer lo tirado", lambda: count("a") == N and count(trash) == N)
    shot(f"{os.environ['NEST']}/sel-2.png")
    print("lo más que ha ocupado", mem("VmHWM"), "MB")
    p.click(X0 + 1166, 50); a.wait(5)
finally:
    k.terminate(); k.wait(5)
    shutil.rmtree(W, ignore_errors=True)
print(open(log).read().strip().splitlines()[-1])
print("TODO BIEN" if not bad else "MAL")
sys.exit(bool(bad))
