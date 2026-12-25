"""How long emptying takes, against `rm -rf`, over made-up trees in a trash of its own.

    vaciar.py KIND N     KIND: hojas (300 folders of 100), plana (20,000 in one), nudos (8,000 folders, 6 deep)
"""
import os, shutil, subprocess, sys, time
W = '/var/tmp/explorer-prueba/vaciar'
S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas")
def make(kind, top):
    os.makedirs(top)
    if kind == 'hojas':
        for d in range(300):
            os.mkdir(f'{top}/d{d}')
            for f in range(100): open(f'{top}/d{d}/f{f}', 'wb').write(b'x' * 200)
    elif kind == 'plana':
        for f in range(20000): open(f'{top}/f{f}', 'wb').write(b'x' * 200)
    elif kind == 'nudos':
        ways = [top]
        for d in range(8000):
            w = f'{ways[d // 6]}/n{d}'
            os.mkdir(w); ways.append(w)
            for f in range(3): open(f'{w}/f{f}', 'wb').write(b'x' * 200)
kind, n = sys.argv[1], int(sys.argv[2])
shutil.rmtree(W, ignore_errors=True)
os.makedirs(W + '/Trash/files'); os.makedirs(W + '/Trash/info')
ours, theirs = [], []
for i in range(n):
    for who in (('a', 'b') if i % 2 else ('b', 'a')):
        make(kind, f'{W}/Trash/files/{who}')
        os.sync()
        t = time.perf_counter()
        if who == 'a':
            r = subprocess.run([S + '/bin/optest', W + '/Trash', 'erase', '-', '-', W + '/Trash/files/a'], capture_output=True, text=True)
            ours.append(time.perf_counter() - t)
            assert 'bien' in r.stderr, r.stderr
        else:
            subprocess.run(['rm', '-rf', W + '/Trash/files/b'], check=True)
            theirs.append(time.perf_counter() - t)
        assert not os.path.exists(f'{W}/Trash/files/{who}')
print(kind, 'nuestro', ' '.join(f'{x*1000:.0f}' for x in ours), 'ms   rm', ' '.join(f'{x*1000:.0f}' for x in theirs), 'ms   ', r.stderr.strip())
shutil.rmtree(W)
