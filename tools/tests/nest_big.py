"""A huge folder: opening, scrolling, going to the end, sorting and filtering."""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
from nest import *
S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas")
OUT = os.environ["NEST"]
X0, Y0 = 50, 64
SIDE, BAR, HEAD, ROW = 212, 56, 32, 30
big = sys.argv[1]
k = kwin()
try:
    a = app(f"{S}/bin/explorer", args=(big,), log="big.log")
    t = time.time()
    p = Pretend()
    time.sleep(float(sys.argv[2]) if len(sys.argv) > 2 else 3)
    rss = lambda: [l for l in open(f"/proc/{a.pid}/status") if l.startswith(("VmRSS", "VmHWM"))]
    def cpu():
        f = open(f"/proc/{a.pid}/stat").read().rsplit(")", 1)[1].split()
        return (int(f[11]) + int(f[12])) / os.sysconf("SC_CLK_TCK")
    print("memoria", rss())
    shot(f"{OUT}/big-a.png")
    c = cpu(); time.sleep(2); print("CPU en reposo durante 2 s:", round(cpu() - c, 3), "s")
    p.move(X0 + 600, Y0 + 400)
    c = cpu(); t = time.time()
    for i in range(300):
        p.wheel(15); time.sleep(0.006)
    print("300 pasos de rueda:", round(time.time() - t, 2), "s, CPU", round(cpu() - c, 2), "s")
    time.sleep(0.5); shot(f"{OUT}/big-b.png")
    p.key(END); time.sleep(0.6); shot(f"{OUT}/big-c.png")
    p.key(HOME); time.sleep(0.4)
    p.click(X0 + 1040, Y0 + BAR + 16); time.sleep(1.5); shot(f"{OUT}/big-d.png")   # by size
    p.click(X0 + SIDE + 70, Y0 + BAR + 16); time.sleep(1.0)
    p.write("2000"); time.sleep(0.8); p.write("99"); time.sleep(0.8); shot(f"{OUT}/big-e.png")
    p.key(ESC); time.sleep(0.8)
    p.key(30, (CTRL,)); time.sleep(0.8); shot(f"{OUT}/big-f.png")
    print("memoria", rss())
    p.key(16, (CTRL,)); time.sleep(0.5)
    if a.poll() is None:
        a.send_signal(2)
        p.click(X0 + 1166, 50); time.sleep(0.5)
    a.wait(3)
finally:
    k.terminate(); k.wait(5)
print(open(os.environ["NEST"] + "/big.log").read()[-2500:])
