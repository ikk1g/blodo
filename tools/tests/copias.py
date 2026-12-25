"""Copies FOLDER, which has to be in /var/tmp/explorer-prueba, N times: ours against `cp -a`.

    copias.py FOLDER N
"""
import os, subprocess, time, shutil, sys
S=os.environ.get("PRUEBAS", "/tmp/explorer-pruebas"); W="/var/tmp/explorer-prueba"
def run(name, cmd):
    os.sync(); t=time.perf_counter(); r=subprocess.run(cmd,capture_output=True,text=True); dt=time.perf_counter()-t
    shutil.rmtree(W+"/b"); os.mkdir(W+"/b")
    if r.returncode or "MAL" in r.stderr: print(name, r.stderr)
    return dt
what=sys.argv[1]; n=int(sys.argv[2])
kinds={"cp -a":["cp","-a",f"{W}/{what}",f"{W}/b/x"], "nuestro":[f"{S}/bin/optest",f"{W}/t","copy","-",f"{W}/b",f"{W}/{what}"]}
got={k:[] for k in kinds}
for _ in range(n):
    for k,c in kinds.items(): got[k].append(run(k,c))
for k,v in got.items(): print(f"{what:7} {k:8}", " ".join(f"{x*1000:6.0f}" for x in v),"ms, mejor", f"{min(v)*1000:.0f}")
