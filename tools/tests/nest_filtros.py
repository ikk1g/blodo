"""Check the actual selection after typing filters, including a search in subfolders."""
import os
import tempfile
import time
from pathlib import Path
from nest import Clipboard, Pretend, app, kwin, shot, CTRL, SHIFT, ESC

out = os.environ["NEST"]
k = kwin()
try:
    with tempfile.TemporaryDirectory() as home:
        root = Path(home)
        (root / "Fotos").mkdir()
        for name in ("uno.PDF", "uno.pdf.bak", "Fotos/dos.jpg", "Fotos/dos.pdf"):
            (root / name).touch()
        a = app(os.environ["PRUEBAS"] + "/bin/explorer", args=(home,), home=home)
        try:
            time.sleep(0.8)
            p = Pretend()
            def check(query, expected):
                for c in query:
                    if c == ":": p.key(39, (SHIFT,))
                    elif c == "*": p.key(9, (SHIFT,))
                    else: p.write(c)
                time.sleep(0.35)
                shot(f"{out}/{expected.replace('/', '-')}.png")
                p.click(370, 166)
                p.key(46, (CTRL,))
                time.sleep(0.15)
                got = Clipboard().look().get("text/uri-list", b"").strip()
                assert got == (root / expected).as_uri().encode(), (query, got)
                p.key(ESC)
                time.sleep(0.1)
            check("*.pdf", "uno.PDF")
            check("tipo:carpeta", "Fotos")
            p.key(33, (CTRL,))
            check("fotos ext:pdf", "Fotos/dos.pdf")
            assert a.poll() is None
        finally:
            a.terminate()
            a.wait(3)
finally:
    k.terminate()
    k.wait(5)
