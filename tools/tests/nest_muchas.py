"""Goes in and out of N folders (300 by default) and searches now and then: nothing may pile up,
neither open files, nor folders being watched, nor memory."""
import os, shutil, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from nest import *
S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
W = "/dev/shm/prueba-muchas"
shutil.rmtree(W, ignore_errors=True)
for i in range(N):
    os.makedirs(f"{W}/c{i:04}")
    for k in range(20): open(f"{W}/c{i:04}/archivo {k}.txt", "w").write("x" * k)
log = os.environ["NEST"] + "/muchas.log"
# Reading a folder leaves its mark here.
stamp = lambda i: os.stat(f"{W}/c{i:04}").st_atime_ns
before = [stamp(i) for i in range(N)]
k = kwin()
try:
    a = app(f"{S}/bin/explorer", args=(W,), log="muchas.log")
    time.sleep(1.0)
    p = Pretend()

    def now():
        fds = os.listdir(f"/proc/{a.pid}/fd"); watched = 0
        for f in fds:
            try: watched += open(f"/proc/{a.pid}/fdinfo/{f}").read().count("inotify wd:")
            except OSError: pass
        rss = next(int(l.split()[1]) // 1024 for l in open(f"/proc/{a.pid}/status") if l.startswith("VmRSS"))
        return len(fds), watched, rss, len(os.listdir(f"/proc/{a.pid}/task"))

    def go(times):
        for i in range(times):
            p.key(DOWN); p.key(ENTER); time.sleep(0.012)
            if i % 25 == 24:
                p.key(33, (CTRL,)); p.write("7"); time.sleep(0.05); p.key(ESC); p.key(ESC)
            p.key(LEFT); time.sleep(0.012)
    go(20); time.sleep(2.5); first = now()
    go(N - 20); time.sleep(2.5); last = now()
    print("abiertos, vigiladas, MB, hilos: tras 20 carpetas", first, f"y tras {N}", last, "" if a.poll() is None else f"MUERTO {a.poll()}")
    seen = sum(stamp(i) != before[i] for i in range(N))
    a.terminate(); a.wait(3)
finally:
    k.terminate(); k.wait(5)
    shutil.rmtree(W, ignore_errors=True)
print(seen, "carpetas distintas leídas,", open(log).read().count("2 de 20 que buscan '7'"), "búsquedas dentro de una")
ok = seen >= N * 0.95 and last[0] <= first[0] + 2 and last[1] <= first[1] + 1 and last[2] <= first[2] + 12
print("TODO BIEN" if ok else "MAL")
sys.exit(not ok)
