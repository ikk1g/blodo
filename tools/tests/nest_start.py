"""How long it takes to start.

    nest_start.py [PROGRAM] [TIMES]
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
from nest import *
S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas")
prog = sys.argv[1] if len(sys.argv) > 1 else f"{S}/bin/explorer"
n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
k = kwin()
try:
    for i in range(n):
        a = app(prog, log=f"start{i}.log")
        time.sleep(0.7)
        a.terminate(); a.wait(3)
        text = [l.rstrip() for l in open(os.environ["NEST"] + f"/start{i}.log") if "WARN" not in l and l.strip()]
        print("\n".join(text) if i == n - 1 else [l for l in text if "first frame" in l])
finally:
    k.terminate(); k.wait(5)
