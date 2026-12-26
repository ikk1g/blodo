"""Looking at what other programs know how to read, in a real window: PDF, videos, songs, photos and archives.
What shows and how long it takes, going through pages and through many files, and that no program is left behind."""
import io, os, re, shutil, subprocess, sys, tarfile, time
sys.path.insert(0, os.path.dirname(__file__))
from nest import *
S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas"); OUT = os.environ["NEST"]; W = f"/dev/shm/prueba-fuera{os.environ.get('N', '')}"
SCALE = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
PAGES, MANY = 40, 30
bad = 0
def check(what, ok, more=""):
    global bad; bad += not ok; print("  ", "bien" if ok else "MAL ", what, "" if ok else more, flush=True)
def pdf(pages, w=595, h=842):
    """Each page is the orders that draw it."""
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [%s] /Count %d >>" % (b" ".join(b"%d 0 R" % (3 + 2 * i) for i in range(len(pages))), len(pages))]
    for n, draw in enumerate(pages): objs += [b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] /Contents %d 0 R /Resources << >> >>" % (w, h, 4 + 2 * n), b"<< /Length %d >>\nstream\n%s\nendstream" % (len(draw), draw)]
    out = b"%PDF-1.4\n"; at = []
    for i, o in enumerate(objs): at.append(len(out)); out += b"%d 0 obj\n%s\nendobj\n" % (i + 1, o)
    end = len(out); out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % a for a in at)
    return out + b"trailer << /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, end)
def run(*argv): subprocess.run(argv, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
ffmpeg = lambda *a: run("ffmpeg", "-v", "error", "-nostdin", "-y", *a)
# Every page has its own grey, so one look says which it is.
grey = lambda n: 40 + 5 * n

shutil.rmtree(W, ignore_errors=True); os.makedirs(W + "/a vídeos")
open(W + "/b libro.pdf", "wb").write(pdf([b"%.4f g 0 0 595 842 re f" % (grey(n) / 255) for n in range(PAGES)]))
run("gs", "-q", "-sDEVICE=pdfwrite", "-dEncryptionR=3", "-dKeyLength=128", "-sOwnerPassword=uno", "-sUserPassword=dos", "-o", W + "/c secreto.pdf", W + "/b libro.pdf")
open(W + "/d roto.pdf", "wb").write(b"%PDF-1.7\n" + bytes(range(256)) * 40)
# So many see-through strokes that it takes seconds.
open(W + "/e lento.pdf", "wb").write(pdf([b"30 w 1 0 0 RG " + b"".join(b"%d 0 m %d 842 l %d 0 l %d 842 l S " % (n % 595, (n * 7) % 595, (n * 13) % 595, (n * 29) % 595) for n in range(60000))]))
Image.new("RGB", (640, 640), (200, 30, 60)).save(W + "/tapa.png"); Image.new("RGB", (900, 500), (30, 160, 60)).save(W + "/f foto.tiff")
ffmpeg("-f", "lavfi", "-i", "color=c=0x2040c0:s=1920x1080:r=25:d=83", "-c:v", "libx264", "-preset", "ultrafast", W + "/g vídeo.mp4")
ffmpeg("-f", "lavfi", "-i", "sine=440:duration=187", "-i", W + "/tapa.png", "-map", "0", "-map", "1", "-c:v", "copy", "-disposition:v", "attached_pic", W + "/h canción.flac")
ffmpeg("-f", "lavfi", "-i", "sine=440:duration=5", W + "/i sin portada.flac"); os.remove(W + "/tapa.png")
with tarfile.open(W + "/j copia.tar.gz", "w:gz") as t:
    for n in range(1500): it = tarfile.TarInfo(f"dir {n % 9}/cosa {n}.txt"); it.size = n; t.addfile(it, io.BytesIO(bytes(n)))
run("7z", "a", "-pdos", "-mhe=on", W + "/k cerrado.7z", W + "/f foto.tiff")
for n in range(MANY): shutil.copy(W + "/g vídeo.mp4", f"{W}/a vídeos/vídeo {n:02}.mp4")
k = kwin(scale=SCALE)
LOG = OUT + "/fuera.log"
def seen(): return [m.groups() for m in re.finditer(r"^(\S+ \S+) to look at (.*?): (.*)$", open(LOG).read(), re.M)]
def last(name, what="", end=3.0):
    """What the card says that it has, once it is about `name` and says `what`."""
    until = time.time() + end
    while time.time() < until:
        got = seen()
        for g in reversed(got[-4:]):
            if g[1].endswith("/" + name) and g[2].startswith(what): return g
        time.sleep(0.005)
    return seen()[-1:] and seen()[-1]
def view(name): return shot(f"{OUT}/fuera-{name}.png")
X0, Y0 = 50, 64
def dot(im, x, y): return im.getpixel((int((X0 + x) * SCALE), int((Y0 + y) * SCALE)))
near = lambda a, b, d=8: all(abs(i - j) <= d for i, j in zip(a, b))
def children():
    """The programs it has started and are still there, whatever state they are in."""
    out = []
    for t in os.listdir(f"/proc/{a.pid}/task"):
        try:
            for c in open(f"/proc/{a.pid}/task/{t}/children").read().split(): out.append(re.search(r"\((.*)\) (.)", open(f"/proc/{c}/stat").read()).groups())
        except OSError: pass
    return out
def none_left(end=1.0):
    until = time.time() + end
    while children() and time.time() < until: time.sleep(0.01)
    return children()
def show(im): return dot(im, 590, 400)
def page_there(n, end=3.0):
    """Waits until page `n` is on the screen."""
    until = time.time() + end
    while time.time() < until:
        got = show(view("pagina"))
        if near(got, (grey(n),) * 3, 2): return True, got
    return False, got
memory = lambda: int(re.search(r"VmRSS:\s+(\d+)", open(f"/proc/{a.pid}/status").read()).group(1)) // 1024
try:
    a = app(f"{S}/bin/explorer", args=(W,), log="fuera.log", home=W); time.sleep(0.8); p = Pretend(); p.move(700, 700); time.sleep(0.1)
    click = lambda x, y: p.click(X0 + x, Y0 + y); row = lambda n: click(500, 88 + 30 * n + 15)
    paper = dot(view("0"), 700, 700); check("hay lista", paper == (10, 10, 10), paper)

    row(1); p.key(57); got = last("b libro.pdf"); high = 592 * int(SCALE + 0.9)
    size = got and re.fullmatch(rf"page 1 of {PAGES} as (\d+)x(\d+)", got[2]); check("un PDF, del alto de la tarjeta", size and int(size[2]) == high and abs(int(size[1]) - high * 595 / 842) <= 1.5, got); print("     la primera página:", got[0])
    check("se ve", *page_there(0))
    time.sleep(0.3); p.key(PGDN); check("página abajo", *page_there(1)); print("     la segunda, leída antes:", last("b libro.pdf", "page 2 ")[0])
    p.move(X0 + 590, Y0 + 400); p.wheel(15); check("la rueda pasa una", *page_there(2)); p.wheel(-15); check("y la devuelve", *page_there(1))
    p.key(END); check("fin", *page_there(PAGES - 1)); p.key(PGDN); time.sleep(0.2); check("no hay más allá", *page_there(PAGES - 1))
    p.key(HOME); check("inicio", *page_there(0))
    first = memory()
    for turn in range(3):
        for n in range(PAGES - 1): p.key(PGDN); time.sleep(0.012)
        t = time.time(); ok = page_there(PAGES - 1); print(f"     al soltar la tecla tras {PAGES} páginas: {(time.time() - t) * 1000:.0f} ms, {memory()} MB"); check("se ve la última", *ok)
        for n in range(PAGES - 1): p.key(PGUP); time.sleep(0.012)
        check("y la primera", *page_there(0))
    check("no acumula memoria", memory() < first + 60, (first, memory())); check("ni programas", not none_left(), children())

    p.key(DOWN); got = last("c secreto.pdf"); check("uno con contraseña", got and got[2] == "nothing (-4)", got); time.sleep(0.15); view("1")
    p.key(DOWN); got = last("d roto.pdf"); check("uno roto", got and got[2] == "nothing (-3)", got); time.sleep(0.15); view("2")
    # The slow one is not waited for: neither to go on, nor to close the card.
    n = len(seen()); p.key(DOWN); time.sleep(0.7); im = view("3"); busy = children(); check("el lento se está haciendo", busy and all(c[0] == "pdftoppm" for c in busy) and len(seen()) == n or any(c[0] == "pdftoppm" for c in busy), (busy, seen()[n:]))
    t = time.time(); p.key(ESC)
    while show(view("4")) != paper and time.time() < t + 3: pass
    print(f"     cerrar la tarjeta mientras: {(time.time() - t) * 1000:.0f} ms"); check("se cierra sin esperarlo", time.time() - t < 0.5)
    check("y el programa se va", not none_left(0.3), children())
    row(4); p.key(57); time.sleep(0.4); t = time.time(); p.key(DOWN); got = last("f foto.tiff"); print(f"     pasar del lento al siguiente: {(time.time() - t) * 1000:.0f} ms"); check("un tiff", got and got[2] == "a picture of 900x500 as 900x500", got)
    time.sleep(0.2); im = view("5"); check("se ve", near(show(im), (30, 160, 60)), show(im))
    p.key(DOWN); got = last("g vídeo.mp4"); wide = round((1180 - 32 if SCALE == int(SCALE) else 0) * SCALE)
    check("un vídeo", got and re.fullmatch(r"a picture of 1920x1080 as \d+x\d+, 83 s long", got[2]), got); print("     al pasar:", got[0]); time.sleep(0.2); im = view("6"); check("se ve", near(show(im), (32, 64, 192), 12), show(im))
    p.key(DOWN); got = last("h canción.flac"); check("una canción, su portada", got and got[2].startswith("a picture of 640x640 as ") and got[2].endswith(", 187 s long"), got); print("     al pasar:", got[0]); time.sleep(0.2); im = view("7"); check("se ve", near(show(im), (200, 30, 60)), show(im))
    p.key(DOWN); got = last("i sin portada.flac"); check("y una sin ella", got and got[2] == "nothing (0)", got)
    p.key(DOWN); got = last("j copia.tar.gz"); check("un tar.gz", got and got[2] == "1500 names in an archive", got); print("     al pasar:", got[0]); time.sleep(0.2); view("8")
    p.key(DOWN); got = last("k cerrado.7z"); check("un 7z con contraseña", got and got[2] == "nothing (-4)", got); time.sleep(0.15); view("9")
    p.key(ESC)

    # Many videos go by with the arrow held down.
    row(0); p.key(ENTER); time.sleep(0.4); row(0); p.key(57); got = last("vídeo 00.mp4"); check("los vídeos de una carpeta", got and got[2].startswith("a picture of 1920x1080"), got); print("     el primero:", got[0])
    time.sleep(0.6); first = memory(); most = 0
    for turn in range(3):
        for n in range(MANY - 1): p.key(DOWN); time.sleep(0.012); most = max(most, len(children()))
        t = time.time(); got = last(f"vídeo {MANY - 1}.mp4"); print(f"     al soltar la flecha tras {MANY}: {(time.time() - t) * 1000:.0f} ms ({got and got[0]}), {memory()} MB"); check("se ve el último", got and got[1].endswith(f"vídeo {MANY - 1}.mp4"), got)
        for n in range(MANY - 1): p.key(UP); time.sleep(0.012); most = max(most, len(children()))
        last("vídeo 00.mp4")
    print(f"     programas a la vez, como mucho: {most}"); check("no se amontonan", most <= 8, most)
    time.sleep(0.3); check("no acumula memoria", memory() < first + 120, (first, memory())); check("ni programas", not none_left(), children())
    # The same, from the pages and videos of a card that is closed at once.
    for n in range(12): p.key(57); time.sleep(0.03); p.key(ESC); time.sleep(0.01)
    check("abrir y cerrar deprisa no deja nada", not none_left(), children())
    check("sigue viva", a.poll() is None)
    # Nor does closing the window, with its button, while one works.
    p.key(ALT, ()); p.key(BACK); time.sleep(0.3); row(4); p.key(57); time.sleep(0.4); left = [c for t in os.listdir(f"/proc/{a.pid}/task") for c in open(f"/proc/{a.pid}/task/{t}/children").read().split()]
    p.click(X0 + 1166, Y0 - 14); t = time.time(); a.wait(3); print(f"     cerrar la ventana mientras: {(time.time() - t) * 1000:.0f} ms"); check("al cerrar la ventana tampoco", left and not any(os.path.exists(f"/proc/{c}") for c in left), left)
finally:
    k.terminate(); k.wait(5); shutil.rmtree(W)
print("TODO BIEN" if not bad else f"{bad} FALLOS"); print(open(LOG).read()[-200:])
sys.exit(bad > 0)
