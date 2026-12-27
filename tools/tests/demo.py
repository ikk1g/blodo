"""Makes a home folder with made-up files, for looking at the explorer without showing real ones."""
import gzip, io, math, os, random, shutil, struct, subprocess, sys, tarfile, time, zipfile, zlib
root = sys.argv[1]
random.seed(4)
now = time.time()
def put(path, size=0, age=0, mode=None):
    p = os.path.join(root, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f: f.truncate(size)
    os.utime(p, (now - age, now - age))
    if mode: os.chmod(p, mode)
def folder(path, age=0):
    p = os.path.join(root, path); os.makedirs(p, exist_ok=True); os.utime(p, (now - age, now - age))
H, D = 3600, 86400
for i in range(1, 38): put(f"Pictures/verano/foto {i}.jpg", random.randint(1_800_000, 6_400_000), 120*D + i*H)
for n, s, a in [("factura luz.pdf", 184_220, 3*D), ("contrato piso.pdf", 1_204_998, 40*D), ("notas.md", 3_120, 2*H), ("presupuesto.ods", 48_211, 9*D), ("receta croquetas.txt", 1_002, 200*D), ("plan entrenamiento.docx", 220_100, 12*D)]:
    put("Documents/" + n, s, a)
for n, s, a in [("cachyos-desktop-260118.iso", 2_840_000_000, 6*D), ("node-v26.tar.xz", 31_200_000, 1*D), ("wallpaper rojo.png", 4_820_113, 5*H), ("demo.mp4", 182_400_211, 2*D), ("tema.flac", 38_220_800, 15*D), ("instalador.AppImage", 98_220_104, 33*D)]:
    put("Downloads/" + n, s, a, 0o755 if n.endswith("AppImage") else None)
put("Desktop/lista.txt", 311, 4*D)
put("Music/disco/01 intro.mp3", 4_100_000, 400*D)
put("Videos/viaje.mkv", 1_320_400_000, 90*D)
P = "Projects/latido/"
for n, s, a in [("README.md", 5_120, 26*H), ("LICENSE", 1_071, 300*D), ("package.blood", 412, 5*H), ("workspace.blood", 98, 5*H), ("main.blood", 9_231, 600), ("latido.blood", 22_871, 1_500), ("pulso_tests.blood", 6_020, 3*H), ("foto portada.png", 812_331, 8*D), ("sonido corazón.wav", 2_204_100, 8*D), ("datos.json", 91_022, 2*D), ("build.sh", 640, 2*D), ("latido", 1_320_004, 500), ("capturas.zip", 14_200_310, 20*D)]:
    put(P + n, s, a, 0o755 if n in ("build.sh", "latido") else None)
for n, a in [("assets", 8*D), ("docs", 30*D), ("src", 900), (".git", 700), ("pkg", 3*D)]: folder(P + n, a)
put(P + "src/latido.blood", 100, 900)
try: os.symlink("no-existe", os.path.join(root, P, "enlace roto"))
except FileExistsError: pass
put(P + ".gitignore", 40, 90*D)
folder("Projects/explorer", 60)
folder("Desktop/vacía", 5*D)
put(".bashrc", 900, 500*D)

# Something to look at with the space bar: these have real contents.
W = "Projects/web personal/"
def write(path, what, age):
    put(path, 0, age)
    with open(os.path.join(root, path), "wb") as f: f.write(what if isinstance(what, bytes) else what.encode())
    os.utime(os.path.join(root, path), (now - age, now - age))
def png(w, h, points, alpha=False):
    """`points(y)` gives the bytes of a row."""
    part = lambda name, b: struct.pack(">I", len(b)) + name + b + struct.pack(">I", zlib.crc32(name + b))
    raw = b"".join(b"\0" + points(y) for y in range(h))
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6 if alpha else 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(raw, 6)) + part(b"IEND", b"")
def dusk(w, h, sky=(240, 78, 70), at=0.62):
    """A red sun that goes down behind some hills, under a sky of that colour near them."""
    far = [int(h * (0.70 + 0.05 * math.sin(x / w * 9) + 0.02 * math.sin(x / w * 31))) for x in range(w)]
    near = [int(h * (0.82 + 0.06 * math.sin(x / w * 5 + 2) + 0.015 * math.sin(x / w * 47))) for x in range(w)]
    cx, cy, r = int(w * at), int(h * 0.60), int(h * 0.17)
    def row(y):
        t = y / h
        out = bytearray(bytes((int(40 + (sky[0] - 40) * t), int(8 + (sky[1] - 8) * t * t), int(30 + (sky[2] - 30) * t))) * w)
        if abs(y - cy) < r:
            half = int(math.sqrt(r * r - (y - cy) ** 2))
            left, right = max(cx - half, 0), min(cx + half, w)
            out[left * 3:right * 3] = bytes((255, 214 - int(90 * t), 120)) * (right - left)
        if t > 0.6:
            for x in range(w):
                if y >= near[x]: out[x * 3:x * 3 + 3] = b"\x16\x08\x0c"
                elif y >= far[x]: out[x * 3:x * 3 + 3] = b"\x58\x12\x22"
        return bytes(out)
    return png(w, h, row)
def ring(n):
    """Red, round and with a hole, over nothing."""
    def row(y):
        out = bytearray()
        for x in range(n):
            d = math.hypot(x - n / 2 + 0.5, y - n / 2 + 0.5) / n
            out += bytes((225, 20, 50, int(255 * max(0.0, min(1.0, (0.48 - d) * n, (d - 0.22) * n)))))
        return bytes(out)
    return png(n, n, row, True)
write(W + "atardecer.png", dusk(1600, 1000), 9*D)
write(W + "sello.png", ring(180), 9*D)
write(W + "logo.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">\n  <path fill="#e01432" d="M32 4 C32 4 12 28 12 42 A20 20 0 0 0 52 42 C52 28 32 4 32 4 Z"/>\n  <path fill="none" stroke="#ffffff" stroke-width="4" stroke-linecap="round" d="M22 42 A10 10 0 0 0 32 52"/>\n</svg>\n', 9*D)
write(W + "index.html", """<!DOCTYPE html>
<html lang="es">
  <head>
    <meta charset="utf-8">
    <title>Mi página</title>
    <link rel="stylesheet" href="estilo.css">
  </head>
  <body>
    <!-- El menú va aquí cuando haya más de una página. -->
    <h1 class="grande">Hola, soy yo</h1>
    <p>Hago fotos, programas y croquetas, no siempre en ese orden.</p>
    <img src="atardecer.png" alt="Un atardecer rojo detrás de unos montes" width="800">
  </body>
</html>
""", 6*D)
write(W + "servidor.py", """#!/usr/bin/env python3
\"\"\"Sirve la página en casa, para verla antes de subirla.\"\"\"
import http.server
import sys

PUERTO = 8080


class Servidor(http.server.SimpleHTTPRequestHandler):
    # Sin esto el navegador enseña lo de ayer.
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, formato, *args):
        if "-v" in sys.argv:
            print(formato % args, file=sys.stderr)


def main():
    with http.server.ThreadingHTTPServer(("127.0.0.1", PUERTO), Servidor) as s:
        print(f"abierto en http://localhost:{PUERTO}")
        try:
            s.serve_forever()
        except KeyboardInterrupt:
            return 0


if __name__ == "__main__":
    sys.exit(main())
""" + "".join(f"# línea de relleno {i}\n" for i in range(1, 60)), 5*D)
write(W + "carta.txt", "Querida Marta:\n\n" + "Te escribo desde el tren, que hoy va despacio porque ha llovido toda la noche y el río baja con ganas de llevarse el puente. " * 3 + "\n\nLlevo las fotos del verano en un sobre y la receta de las croquetas en la cabeza, que es donde mejor se guarda.\n\nUn abrazo,\nT.\n", 4*D)
write(W + "pendiente.txt", b"", 3*D)
write(W + "tipografía.woff2", b"wOF2" + bytes(random.randrange(256) for _ in range(22_000)), 60*D)
with zipfile.ZipFile(os.path.join(root, W, "copia.zip"), "w") as z:
    for n in ["index.html", "carta.txt", "atardecer.png", "servidor.py"]: z.write(os.path.join(root, W, n), "web/" + n)
    z.writestr("web/fotos/verano/playa 1.txt", "sol")
    z.writestr("web/fotos/verano/playa 2.txt", "arena")
os.utime(os.path.join(root, W, "copia.zip"), (now - 2*D, now - 2*D))
folder(W + "borradores", 30*D)

# A folder for the grid: pictures of every shape, with names short and long, and something else.
G = "Pictures/acuarelas/"
for i, (n, w, h) in enumerate([("amanecer.png", 480, 320), ("bahía desde el faro con la marea baja.png", 480, 270), ("cala.png", 420, 420), ("dunas y viento de levante, segunda versión.png", 480, 320),
        ("eclipse.png", 300, 460), ("faro.png", 260, 480), ("gran panorámica de la sierra.png", 720, 200), ("hoguera_de_san_juan_2025.png", 480, 320), ("isla.png", 480, 300), ("junio.png", 400, 300),
        ("kiosco.png", 480, 320), ("lluvia sobre el puerto.png", 480, 360), ("mar.png", 480, 320), ("niebla.png", 480, 270), ("ocaso.png", 480, 320), ("playa.png", 480, 320),
        ("quilla.png", 320, 480), ("río.png", 480, 320), ("sol.png", 96, 64), ("tarde.png", 480, 320), ("última luz.png", 480, 320), ("valle.png", 480, 240)]):
    write(G + n, dusk(w, h, ((240, 78, 70), (250, 150, 60), (110, 120, 200), (230, 90, 150), (90, 170, 170), (245, 190, 120))[i % 6], 0.25 + 0.5 * (i * 7 % 10) / 10), (i + 1)*D)
write(G + "sello.png", ring(180), 9*D)
write(G + "lista de colores.txt", "siena\nocre\ncarmín\n", 9*D)
write(G + ".apuntes.png", dusk(300, 200), 9*D)
folder(G + "bocetos", 3*D)
folder(G + "marcos y passepartouts", 5*D)
put(G + "rota.jpg", 40_000, 7*D)
folder(G[:-1], 1*D)
for i in range(1, 9): put(W + f"borradores/idea {i}.md", 700 * i, i*D)
folder(W[:-1], 50*D)

# The same with what other programs know how to read.
L = "Projects/viaje a Lisboa/"
def pdf(pages):
    """Each page is what goes in it: a title, and lines."""
    esc = lambda t: t.encode("cp1252").replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [%s] /Count %d >>" % (b" ".join(b"%d 0 R" % (5 + 2 * i) for i in range(len(pages))), len(pages)),
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>", b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>"]
    for n, (title, lines) in enumerate(pages):
        text = b"0.88 0.08 0.2 rg 0 800 595 42 re f 0 g BT /F2 26 Tf 56 730 Td (%s) Tj ET\n" % esc(title)
        for i, line in enumerate(lines): text += b"BT /F1 13 Tf 56 %d Td (%s) Tj ET\n" % (690 - 21 * i, esc(line))
        text += b"0.5 g BT /F1 10 Tf 56 40 Td (%d) Tj ET\n" % (n + 1)
        objs.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents %d 0 R /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> >>" % (6 + 2 * n))
        objs.append(b"<< /Length %d >>\nstream\n%sendstream" % (len(text), text))
    out = b"%PDF-1.4\n"; at = []
    for i, o in enumerate(objs): at.append(len(out)); out += b"%d 0 obj\n%s\nendobj\n" % (i + 1, o)
    end = len(out); out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % a for a in at)
    return out + b"trailer << /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, end)
write(L + "billetes.pdf", pdf([
    ("Madrid - Lisboa", ["Tren nocturno, coche 12, asientos 41 y 42", "", "Salida: viernes 6 de marzo, 21:43, Madrid Chamartín", "Llegada: sábado 7 de marzo, 7:20, Lisboa Santa Apolónia", "", "El desayuno está incluido. Presenta este billete, impreso o en el", "teléfono, junto con un documento con foto.", "", "Total: 118,40 €"]),
    ("Lisboa - Madrid", ["Tren nocturno, coche 9, asientos 11 y 12", "", "Salida: martes 10 de marzo, 21:34, Lisboa Santa Apolónia", "Llegada: miércoles 11 de marzo, 8:40, Madrid Chamartín", "", "Total: 118,40 €"]),
    ("Condiciones", [f"{i}. Lo de siempre, en letra pequeña, para que ocupe toda la página." for i in range(1, 28)])]), 20*D)
write(L + "plano.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 300">
  <style>.calle{stroke:#caa;stroke-width:9;fill:none} text{font:bold 15px sans-serif;fill:#511}</style>
  <rect width="480" height="300" fill="#fdf6ec"/>
  <path fill="#bcd9e8" d="M0 250 C120 220 260 290 480 240 V300 H0 Z"/>
  <path class="calle" d="M40 0 V230 M150 0 V235 M260 0 V245 M370 0 V240 M0 60 H480 M0 140 H480"/>
  <path stroke="#e01432" stroke-width="4" stroke-dasharray="9 6" fill="none" d="M40 200 V140 H260 V60 H420"/>
  <circle cx="420" cy="60" r="9" fill="#e01432"/>
  <text x="54" y="205">Santa Apolónia</text><text x="330" y="44">Alfama, 14</text><text x="200" y="278">Tejo</text>
</svg>
""", 18*D)
photos = io.BytesIO()
with tarfile.open(fileobj=photos, mode="w:gz") as t:
    for n in range(1, 13):
        it = tarfile.TarInfo(f"fotos/{'alfama' if n < 7 else 'belém'}/foto {n}.jpg"); it.size = 1500 * n * n; it.mtime = int(now - 10*D); t.addfile(it, io.BytesIO(bytes(it.size)))
write(L + "fotos.tar.gz", photos.getvalue(), 10*D)
write(L + "gastos.csv.gz", gzip.compress("día,qué,euros\n7,café y pastel,3.40\n7,tranvía,3.00\n8,cena,41.50\n".encode(), mtime=0), 9*D)
write(L + "tapa.png", dusk(600, 600), 9*D)
if shutil.which("ffmpeg"):
    at = lambda n: os.path.join(root, L, n)
    make = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *a], check=True)
    make("-loop", "1", "-t", "94", "-r", "2", "-i", at("tapa.png"), "-vf", "crop=600:338:0:200,scale=1280:720", "-c:v", "mpeg4", "-q:v", "4", "-g", "4", at("tranvía.mp4"))
    make("-f", "lavfi", "-i", "sine=220:duration=187", "-i", at("tapa.png"), "-map", "0", "-map", "1", "-c:v", "copy", "-disposition:v", "attached_pic", "-c:a", "flac", at("fado.flac"))
    make("-i", at("tapa.png"), at("miradouro.tiff"))
    for n in ("tranvía.mp4", "fado.flac", "miradouro.tiff"): os.utime(at(n), (now - 8*D, now - 8*D))
os.remove(os.path.join(root, L, "tapa.png"))
folder(L[:-1], 8*D)
