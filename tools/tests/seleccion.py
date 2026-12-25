"""N things chosen at once: to the trash, back, copied, moved, erased.

    seleccion.py N
"""
import os, shutil, subprocess, sys, time
S=os.environ.get("PRUEBAS", "/tmp/explorer-pruebas"); W='/var/tmp/explorer-prueba/s'; n=int(sys.argv[1])
shutil.rmtree(W, ignore_errors=True); os.makedirs(W+'/m'); os.makedirs(W+'/d')
for i in range(n): open(f'{W}/m/f{i}','wb').write(b'x'*100)
def run(what, *rest):
    t=time.perf_counter(); r=subprocess.run([S+'/bin/optest', W+'/Trash', what, *rest], capture_output=True, text=True)
    print(f'{what:8} {(time.perf_counter()-t)*1000:7.0f} ms  ', ' | '.join(r.stderr.strip().splitlines())[:200])
paths=[f'{W}/m/f{i}' for i in range(n)]
run('trash','undo','-',*paths)
assert len(os.listdir(W+'/m'))==n
run('copy','undo',W+'/d',*paths)
run('copy','-',W+'/d',*paths)
run('move','undo',W+'/d',*paths)   # the names are taken there
run('trash','-','-',*paths)
files=[f'{W}/Trash/files/'+x for x in os.listdir(W+'/Trash/files')]
print('en la papelera', len(files))
for i in range(0,len(files),n): run('erase','-','-',*files[i:i+n])
shutil.rmtree(W)
