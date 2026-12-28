"""resumen.py CSV...: median [min-max] and rounds of every column, per program."""
import csv, statistics as st, sys
SKIP = {"test", "program", "round", "order", "noisy", "procs", "capture_ms", "error", "wall_t0"}
for path in sys.argv[1:]:
    rows = list(csv.DictReader(open(path)))
    keys = dict.fromkeys(k for r in rows for k in r if k not in SKIP)
    print("==", path.split("/")[-1])
    for p in dict.fromkeys(r["program"] for r in rows):
        out = [p]
        for k in keys:
            raw = [r.get(k) for r in rows if r["program"] == p]
            v = [float(x) for x in raw if x not in (None, "", "over")]
            over = raw.count("over")
            if v: out.append(f"{k}={st.median(v):g}[{min(v):g}-{max(v):g}]n{len(v)}")
            if over: out.append(f"{k}:over={over}")
        print(" ".join(out))
