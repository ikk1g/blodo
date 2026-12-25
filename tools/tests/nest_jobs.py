"""Short jobs while a long copy goes on, in a real window. nest_jobs.py FOLDER (made here, removed at the end)"""
import sys, os, time, shutil
sys.path.insert(0, os.path.dirname(__file__))
from nest import *
S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas"); OUT = os.environ["NEST"]
W = sys.argv[1]; assert W.endswith("/.prueba-disco"), W
X0, Y0 = 50, 64
SIDE, BAR, HEAD, ROW = 212, 56, 32, 30
row = lambda n: (X0 + SIDE + 120, Y0 + BAR + HEAD + n * ROW + 15)
shutil.rmtree(W, ignore_errors=True)
for d in ("a muchos", "b destino", "casa"): os.makedirs(f"{W}/{d}")
open(f"{W}/nota.txt", "w").write("x")
for d in range(6):
    os.mkdir(f"{W}/a muchos/parte {d}")
    for f in range(60): open(f"{W}/a muchos/parte {d}/foto {f}.raw", "wb").write(os.urandom(1 << 20))
os.sync()
copied = lambda: sum(len(fs) for _, _, fs in os.walk(W + "/b destino"))
def wait_for(what, most=3.0):
    t = time.time()
    while time.time() - t < most:
        if what(): return f"{(time.time() - t) * 1000:.0f} ms"
        time.sleep(0.002)
    return "NUNCA"
k = kwin()
try:
    a = app(f"{S}/bin/explorer", args=(W,), log="jobs.log", home=W + "/casa")
    p = Pretend(); time.sleep(0.8)
    p.click(*row(0)); time.sleep(0.1); p.key(46, (CTRL,)); time.sleep(0.1)          # copy "a muchos"
    p.click(*row(1), times=2); time.sleep(0.3); p.key(47, (CTRL,)); time.sleep(0.15) # paste in "b destino"
    p.key(LEFT, (ALT,)); time.sleep(0.2)
    n = copied()
    p.key(49, (CTRL, SHIFT)); print("carpeta nueva en", wait_for(lambda: os.path.isdir(W + "/carpeta nueva")), "con", n, "copiados"); time.sleep(0.2)
    p.write("hecha"); time.sleep(0.05); p.key(ENTER); print("renombrada en", wait_for(lambda: os.path.isdir(W + "/hecha")), "con", copied(), "copiados")
    time.sleep(0.15); shot(f"{OUT}/jobs-1.png")
    p.key(111); print("tirada en", wait_for(lambda: not os.path.isdir(W + "/hecha")), "con", copied(), "copiados")
    time.sleep(0.15); shot(f"{OUT}/jobs-2.png")
    print("la copia acaba en", wait_for(lambda: copied() == 360, 20))
    time.sleep(0.5)
    p.key(16, (CTRL,)); time.sleep(0.3)
    if a.poll() is None: a.terminate()
    a.wait(20)
finally:
    k.terminate(); k.wait(5)
    shutil.rmtree(W)
    print(open(OUT + "/jobs.log").read()[-400:])
