"""Notes of a tar with numbers that make no sense."""
import io, os, subprocess, sys, tarfile, tempfile, shutil
prog = os.path.abspath(sys.argv[1]); bad = 0
for key in ("mtime", "size", "path", "linkpath", "GNU.sparse.realsize", "GNU.sparse.map"):
    for value in ("18446744073709551615", "99999999999999999999999999", "9223372036854775808", "-9223372036854775808", "-18446744073709551615", "-", "", "1e99", "9223372036854775807", "-1", "nan", "."):
        home = tempfile.mkdtemp(prefix="prueba-pax-", dir="/dev/shm")
        line = f" {key}={value}\n"; n = next(k for k in range(9999) if k == len(line) + len(str(k)))
        note = f"{n}{line}".encode(); assert len(note) == n, note
        with tarfile.open(home + "/a.tar", "w", format=tarfile.USTAR_FORMAT) as f:
            i = tarfile.TarInfo("PaxHeader"); i.type = b"x"; i.size = len(note); f.addfile(i, io.BytesIO(note))
            i = tarfile.TarInfo("uno.txt"); i.size = 4; f.addfile(i, io.BytesIO(b"hola"))
            i = tarfile.TarInfo("dos.txt"); i.size = 4; f.addfile(i, io.BytesIO(b"hola"))
        r = subprocess.run([prog, "/dev/shm/no-existe", "unpack", "-", "-", home + "/a.tar"], capture_output=True, text=True, errors="replace")
        if r.returncode: bad += 1; print("SE CAE", key, value, r.stderr[:200])
        shutil.rmtree(home)
print("TODO BIEN" if not bad else f"{bad} FALLOS")
