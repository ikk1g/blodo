"""A long copy in a real window: its progress, stopping it, undoing it. nest_job.py FOLDER (made here, removed at the end)"""
import sys, os, time, shutil
sys.path.insert(0, os.path.dirname(__file__))
from nest import *
S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas"); OUT = os.environ["NEST"]
W = sys.argv[1]; assert W.endswith("/.prueba-disco"), W
X0, Y0 = 50, 64
SIDE, BAR, HEAD, ROW = 212, 56, 32, 30
row = lambda n: (X0 + SIDE + 120, Y0 + BAR + HEAD + n * ROW + 15)
shutil.rmtree(W, ignore_errors=True)
os.makedirs(W + "/muchos"); os.makedirs(W + "/destino"); os.makedirs(W + "/casa")
for d in range(6):
    os.mkdir(f"{W}/muchos/parte {d}")
    for f in range(60): open(f"{W}/muchos/parte {d}/foto {f}.raw", "wb").write(os.urandom(1 << 20))
os.sync()
k = kwin()
try:
    a = app(f"{S}/bin/explorer", args=(W,), log="job.log", home=W + "/casa", LC_ALL="es_ES.UTF-8")   # its own trash, on this disk
    p = Pretend(); time.sleep(0.8)
    def snap(name):
        t = time.time(); shot(f"{OUT}/job-{name}.png"); print(name, "vivo" if a.poll() is None else "MUERTO", sorted(os.listdir(W + "/destino")), sum(len(fs) for _, _, fs in os.walk(W + "/destino")))
    p.click(*row(2)); time.sleep(0.1)                 # muchos
    p.key(46, (CTRL,)); time.sleep(0.1)               # copy
    p.click(*row(1), times=2); time.sleep(0.4)        # into destino
    p.key(47, (CTRL,)); time.sleep(0.5); snap("1-copiando")
    # The list must stay alive while it copies.
    p.key(LEFT, (ALT,)); time.sleep(0.25); snap("2-otra-carpeta")
    p.key(RIGHT, (ALT,)); time.sleep(0.25)
    snap("3-antes-de-parar")
    p.click(X0 + 908, Y0 + 744); time.sleep(0.4); snap("4-parado")
    p.key(44, (CTRL,)); time.sleep(1.0); snap("5-deshecho"); print("papelera", os.listdir(W + "/casa/.local/share/Trash/files"))
    p.key(16, (CTRL,)); time.sleep(0.3)
    if a.poll() is None: a.terminate()
    a.wait(3)
finally:
    k.terminate(); k.wait(5)
    shutil.rmtree(W)
    print(open(OUT + "/job.log").read()[-1500:])
