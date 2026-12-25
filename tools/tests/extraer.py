"""Archives made by other programs, and by us, have to come out as what went in.

    extraer.py OPTEST FOLDER [KIND...]      FOLDER is what goes in each archive
"""
import os, shutil, stat, subprocess, sys, tempfile

prog, src = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
only = sys.argv[3:]
base, name = os.path.split(src)
work = tempfile.mkdtemp(prefix="prueba-extraer-", dir="/dev/shm")
bad = 0

def tree(top):
    out = {}
    def add(p, rel):
        st = os.lstat(p)
        kind = stat.S_IFMT(st.st_mode)
        link = stat.S_ISLNK(st.st_mode)
        what = os.fsencode(os.readlink(p)) if link else open(p, "rb").read() if stat.S_ISREG(st.st_mode) else b""
        out[os.fsencode(rel)] = (kind, None if link else stat.S_IMODE(st.st_mode), what, None if link else int(st.st_mtime))
        if stat.S_ISDIR(st.st_mode):
            for n in os.listdir(p): add(os.path.join(p, n), os.path.join(rel, n))
    add(top, os.path.basename(top))
    return out

want = tree(src)
ours = lambda end: [prog, "/dev/shm/no-existe", "pack", "-", base, f"x.{end}", name]
odd = lambda k: b"\xff" in k
KINDS = {
    # what makes it, and which things that program does not keep: names that are not UTF-8, links, modes, dates
    "zip-nuestro": ("zip", ours("zip"), ""),
    "zip-infozip": ("zip", ["zip", "-qry", "OUT", name], ""),
    "zip-infozip-0": ("zip", ["zip", "-qry0", "OUT", name], ""),
    "zip-7z": ("zip", ["7z", "a", "-tzip", "-snl", "-bso0", "-bsp0", "OUT", name], "u"),
    "zip-bsdtar": ("zip", ["bsdtar", "--format", "zip", "-cf", "OUT", name], ""),
    "zip-python": ("zip", [sys.executable, "-c", "import os,sys,zipfile\nz=zipfile.ZipFile(sys.argv[1],'w',8)\nfor d,ds,fs in os.walk(sys.argv[2]):\n z.write(d)\n for f in fs:\n  if f.isprintable() and not os.path.islink(d+'/'+f): z.write(d+'/'+f)", "OUT", name], "uld"),
    "tar-nuestro": ("tar", ours("tar"), ""),
    "tar-gnu": ("tar", ["tar", "-cf", "OUT", name], ""),
    "tar-pax": ("tar", ["tar", "--format=pax", "-cf", "OUT", name], ""),
    "tar-ustar": ("tar", ["bsdtar", "--format", "pax", "-cf", "OUT", name], ""),
    "gz-nuestro": ("tar.gz", ours("tar.gz"), ""),
    "gz-gnu": ("tar.gz", ["tar", "-czf", "OUT", name], ""),
    "zst-nuestro": ("tar.zst", ours("tar.zst"), ""),
    "zst-gnu": ("tar.zst", ["tar", "--zstd", "-cf", "OUT", name], ""),
    "xz-nuestro": ("tar.xz", ours("tar.xz"), ""),
    "xz-gnu": ("tar.xz", ["tar", "-cJf", "OUT", name], ""),
    "bz2-gnu": ("tar.bz2", ["tar", "-cjf", "OUT", name], ""),
    "lz4-gnu": ("tar.lz4", ["tar", "-I", "lz4", "-cf", "OUT", name], ""),
    "lzma-gnu": ("tar.lzma", ["tar", "--lzma", "-cf", "OUT", name], ""),
    "7z": ("7z", ["7z", "a", "-snl", "-bso0", "-bsp0", "OUT", name], "u"),
    "cpio": ("cpio", ["bsdtar", "--format", "newc", "-cf", "OUT", name], ""),
    "zip-lzma": ("zip", ["7z", "a", "-tzip", "-mm=LZMA", "-snl", "-bso0", "-bsp0", "OUT", name], "u"),
    "zip-deflate64": ("zip", ["7z", "a", "-tzip", "-mm=Deflate64", "-snl", "-bso0", "-bsp0", "OUT", name], "u"),
}

try:
    for kind, (end, cmd, lost) in KINDS.items():
        if only and kind not in only: continue
        box = os.path.join(work, kind); os.mkdir(box)
        ark = os.path.join(box, "x." + end)
        r = subprocess.run([ark if c == "OUT" else c for c in cmd], cwd=base, capture_output=True, text=True, errors="replace")
        if cmd[0] == prog and os.path.exists(os.path.join(base, "x." + end)): shutil.move(os.path.join(base, "x." + end), ark)
        if not os.path.exists(ark): print(f"MAL  {kind}: no se hizo: {(r.stderr or r.stdout)[-200:]}"); bad += 1; continue
        r = subprocess.run([prog, "/dev/shm/no-existe", "unpack", "-", "-", ark], capture_output=True, text=True, errors="replace")
        said = r.stderr.strip()
        there = sorted(n for n in os.listdir(box) if n != "x." + end)
        wrong = []
        if there != [name]: wrong.append(("hay", there))
        else:
            got = tree(os.path.join(box, name))
            for k in sorted(set(want) | set(got)):
                a, b = want.get(k), got.get(k)
                if "u" in lost and (odd(k) or b is not None and a is None and b"raro" in k): continue
                if "l" in lost and a and stat.S_ISLNK(a[0]): continue
                if a is None or b is None: wrong.append((k[:60], "falta" if b is None else "sobra")); continue
                # This program makes links that start at the root start at the folder.
                if kind in ("7z", "zip-lzma", "zip-deflate64") and stat.S_ISLNK(a[0]) and a[2].startswith(b"/"): continue
                if a[0] != b[0] or a[2] != b[2]: wrong.append((k[:60], "distinto")); continue
                if "m" not in lost and a[1] != b[1]: wrong.append((k[:60], f"permisos {a[1]:o} {b[1]:o}"))
                if "d" not in lost and a[3] != b[3]: wrong.append((k[:60], f"fecha {a[3]} {b[3]}"))
        if not said.startswith("bien"): wrong.append(("dice", said))
        print(f"{'MAL ' if wrong else 'bien'} {kind:15} {said[4:]}", *wrong[:5], sep="\n        " if wrong else " ")
        bad += bool(wrong)
        subprocess.run(["chmod", "-R", "u+rwx", box]); shutil.rmtree(box)
finally:
    subprocess.run(["chmod", "-R", "u+rwx", work]); shutil.rmtree(work, ignore_errors=True)
print("TODO BIEN" if not bad else f"{bad} FALLOS")
sys.exit(bool(bad))
