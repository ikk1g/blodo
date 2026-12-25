"""One big file: ours against `cp`, taking turns.

    grande.py MIB N [cold]
"""
import os, shutil, subprocess, sys, time
S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas"); W = '/var/tmp/explorer-prueba/grande'
mib, n, cold = int(sys.argv[1]), int(sys.argv[2]), 'cold' in sys.argv
shutil.rmtree(W, ignore_errors=True); os.makedirs(W + '/d')
src = W + '/f'
with open(src, 'wb') as f:
    block = os.urandom(1 << 20)
    for i in range(mib): f.write(i.to_bytes(8, 'little') + block[8:])
    f.flush(); os.fsync(f.fileno())
ours, theirs, disk = [], [], []
for i in range(n * 2):
    who = 'a' if (i + i // 2) % 2 else 'b'
    if cold:
        fd = os.open(src, os.O_RDONLY); os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED); os.close(fd)
    os.sync(); time.sleep(0.3)
    t = time.perf_counter()
    if who == 'a':
        r = subprocess.run([S + '/bin/optest', W + '/Trash', 'copy', '-', W + '/d', src], capture_output=True, text=True); assert 'bien' in r.stderr, r.stderr
        ours.append(time.perf_counter() - t)
    else:
        subprocess.run(['cp', '-a', src, W + '/d/f'], check=True); theirs.append(time.perf_counter() - t)
    if i == 1: assert subprocess.run(['cmp', src, W + '/d/f']).returncode == 0
    os.unlink(W + '/d/f')
f = lambda xs: ' '.join(f'{x:.2f}' for x in sorted(xs))
print(f'{mib} MiB', 'fria' if cold else 'en memoria', '| nuestro', f(ours), 's | cp', f(theirs), 's')
shutil.rmtree(W)
