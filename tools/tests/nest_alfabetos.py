"""Names in many alphabets and with emoji: $NEST/alfabetos.png has to show them, and no empty boxes."""
import os, shutil, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from nest import *
S = os.environ.get("PRUEBAS", "/tmp/explorer-pruebas")
W = "/dev/shm/prueba-alfabetos"
NAMES = ["1 vacaciones 🏖️🔥 2026.jpg", "2 familia 👨‍👩‍👧‍👦 y ❤️ y 👍🏽.png", "3 banderas 🇪🇸🇯🇵🇫🇷.txt", "4 日本語のファイル.txt", "5 한국어 파일.pdf",
         "6 中文文件 繁體字.doc", "7 ภาษาไทย ที่นี่.txt", "8 हिन्दी फ़ाइल क्षत्रिय.txt", "9 العربية ملف.txt", "10 עברית קובץ.txt", "11 Русский файл.txt",
         "12 Ελληνικά αρχείο.txt", "13 tiếng Việt Łódź.txt", "14 ✔ ★ ☀ → ½ №.txt", "15 😀😂🥲😭🎉🎵💾📁🫨.mp3", "16 mezcla日本🔥ไทย.txt",
         "17 lo que no hay \U0010FFFD \U000E0FFF fin.txt", "18 ქართული հայերեն.txt", "19 தமிழ் తెలుగు বাংলা.txt", "20 צילום מסך (1) 2026.png", "21 foto\u202egpj.exe",
         "22 " + "مجلد الصور القديمة " * 6 + ".jpg", "23 " + "ش" * 110 + ".jpg"]
shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
for n in NAMES: open(f"{W}/{n}", "w").write(n)
k = kwin()
try:
    a = app(f"{S}/bin/explorer", args=(W,), log="alfabetos.log")
    p = Pretend(); time.sleep(1.2)
    shot(os.environ["NEST"] + "/alfabetos.png")
    # The field where names are written measures them too.
    p.click(50 + 212 + 120, 64 + 56 + 32 + 30 * 3 + 15); time.sleep(0.1); p.key(60); time.sleep(0.4)
    shot(os.environ["NEST"] + "/alfabetos-campo.png")
    # The last two names are below the fold. A wide fallback font used to push
    # the extension off the row and paint the selection over the size and date.
    p.key(ESC); time.sleep(0.1); p.key(END); time.sleep(0.4)
    im = shot(os.environ["NEST"] + "/alfabetos-largos.png")
    red = lambda x, y: im.getpixel((x, y))[0] > 170 and im.getpixel((x, y))[1] < 80
    last = range(64 + 760 - 30 - 25, 64 + 760 - 30 - 5)
    selected = any(red(310, y) for y in last)
    spills = any(red(x, y) for y in last for x in range(998, 1210))
    print("vivo" if a.poll() is None else f"MUERTO {a.poll()}")
    a.terminate(); a.wait(3)
    assert selected and not spills, (selected, spills)
finally:
    k.terminate(); k.wait(5); shutil.rmtree(W, ignore_errors=True)
