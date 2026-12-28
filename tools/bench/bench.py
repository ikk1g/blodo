"""bench.py TEST ROUNDS PROGRAM...: inside the cage, one test on every program, seen from outside.

A private KWin, every window forced to 1280x800, and the screen captured with CaptureArea as fast as it goes. One CSV row per
run goes to /out/TEST.csv and the pictures that the rules picked, with the one before each, to /out/pics/."""
import csv, fcntl, glob, hashlib, os, queue, shutil, signal, subprocess, sys, threading, time, zlib
sys.path.insert(0, "/opt/guiones")
os.environ["NEST"] = "/tmp/nest"; os.makedirs("/tmp/nest/config", exist_ok=True); os.makedirs("/out/pics", exist_ok=True)
import numpy as np
from nest import *

H = os.environ["HOME"]; B = H + "/Projects/bench"
W, T = 1280, 800
F, A, V = 33, 30, 47
PROG = {"blodo": ["/opt/blodo/explorer"], "dolphin": ["dolphin"], "nautilus": ["nautilus"], "thunar": ["thunar"], "nemo": ["nemo"],
        "pcmanfm-qt": ["pcmanfm-qt"], "cosmic": ["cosmic-files"]}
# The names of the rows on screen (x, y, width, height), and the strip where a scroll bar lives. Looked up in the pictures.
NAMES, BARS = {}, {}
exec(open("/opt/guiones/rects.py").read()) if os.path.exists("/opt/guiones/rects.py") else None
LIMIT = float(os.environ.get("LIMIT", "90"))
CALIB = "CALIB" in os.environ
TRACE = "TRACE" in os.environ

bus = None


def grab():
    r, w = os.pipe()
    fcntl.fcntl(w, 1031, 1 << 20)
    fds = Gio.UnixFDList.new(); h = fds.append(w); os.close(w)
    data = []

    def drain():
        while True:
            b = os.read(r, 1 << 20)
            if not b: break
            data.append(b)
        os.close(r)
    t = threading.Thread(target=drain); t.start()
    res, _ = bus.call_with_unix_fd_list_sync("org.kde.KWin", "/org/kde/KWin/ScreenShot2", "org.kde.KWin.ScreenShot2", "CaptureArea",
        GLib.Variant("(iiuua{sv}h)", (0, 0, W, T, {}, h)), None, 0, 10000, fds)
    del fds; t.join(5)
    info = res.unpack()[0]
    assert (info["width"], info["height"], info["stride"]) == (W, T, W * 4), info
    return b"".join(data), time.monotonic()


# ---- processes ----

def procs():
    out = {}
    for d in os.listdir("/proc"):
        if not d.isdigit(): continue
        try:
            s = open(f"/proc/{d}/stat").read()
        except OSError:
            continue
        comm = s[s.index("(") + 1:s.rindex(")")]; f = s[s.rindex(")") + 2:].split()
        out[int(d)] = (comm, (int(f[11]) + int(f[12]) + int(f[13]) + int(f[14])) / os.sysconf("SC_CLK_TCK"))
    return out


def ours():
    return {p: v for p, v in procs().items() if p != os.getpid() and v[0] not in ("kwin_wayland", "bwrap", "Xwayland")}


def used(before):
    return sum(v[1] - before.get(p, (0, 0))[1] for p, v in ours().items())


def pss(skip):
    total, names = 0, []
    for p, (comm, _) in ours().items():
        if p in skip or comm == "dbus-daemon" or comm == "dbus-run-sessio": continue
        try:
            for line in open(f"/proc/{p}/smaps_rollup"):
                if line.startswith("Pss:"): total += int(line.split()[1]); names.append(comm); break
        except OSError:
            pass
    return round(total / 1024, 1), "+".join(sorted(names))


def quiet():
    """Waits until the whole machine is under 10 % for a second. True if it never was."""
    def read():
        v = [int(x) for x in open("/proc/stat").readline().split()[1:9]]
        return sum(v), v[3] + v[4]
    end = time.monotonic() + 20
    while True:
        a = read(); time.sleep(1); b = read()
        busy = 1 - (b[1] - a[1]) / (b[0] - a[0])
        if busy < 0.10: return False
        if time.monotonic() > end: return True


# ---- watching ----

class Frames:
    """The pictures that differ from the one before, each with the time it arrived, squeezed in another thread."""

    def __init__(self):
        self.t, self.z, self.q, self.shots, self.first = [], [], queue.Queue(), [], None
        self.th = threading.Thread(target=self.pack, daemon=True); self.th.start()

    def pack(self):
        while True:
            b = self.q.get()
            if b is None: return
            self.z.append(zlib.compress(b, 1))

    def add(self, b, t):
        self.t.append(t); self.q.put(b)

    def close(self):
        self.q.put(None); self.th.join()

    def pic(self, i):
        return np.frombuffer(zlib.decompress(self.z[i]), np.uint8).reshape(T, W, 4)


def watch(before_cpu=None, limit=LIMIT, until=None, still=1.5):
    """Captures until nothing changes for `still` seconds (and `until` holds, and the programs are not busy)."""
    f = Frames(); last = None; changed = time.monotonic(); start = changed; took = []
    mark, mark_t, busy = None, changed, False
    while True:
        a = time.monotonic(); b, t = grab(); took.append(t - a)
        if b != last:
            last, changed = b, t; f.add(b, t)
        if t - mark_t >= 0.5:
            if mark is not None: busy = used(mark) / (t - mark_t) > 0.10
            mark, mark_t = ours(), t
        if t - changed >= still and (until is None or until()) and not (busy and t - changed < still + 10): break
        if t - start > limit: f.over = True; break
    else:
        pass
    f.over = getattr(f, "over", False); f.took = sorted(took)[len(took) // 2]
    f.close()
    return f


def same(a, b, rect, bar):
    x, y, w, h = rect
    d = (a[y:y + h, x:x + w] != b[y:y + h, x:x + w]).any(axis=2)
    if bar:
        bx, by, bw, bh = bar
        d[max(by - y, 0):max(by + bh - y, 0), max(bx - x, 0):max(bx + bw - x, 0)] = False
    if not d.any(): return True
    ys, xs = np.nonzero(d)
    # A blinking cursor: a thin upright line.
    return xs.max() - xs.min() < 3 and ys.max() - ys.min() < 30


def settled(f, rect, bar):
    """The index of the first picture from which `rect` stays as in the last one."""
    end = f.pic(len(f.t) - 1); i = len(f.t) - 1
    while i > 0 and same(f.pic(i - 1), end, rect, bar): i -= 1
    return i


def save(f, i, path):
    Image.frombuffer("RGBA", (W, T), f.pic(i).tobytes(), "raw", "RGBA", 0, 1).convert("RGB").save(path, compress_level=3)


def judge(f, t0, prog, tag, kind="list", empty=None):
    """names_ms and done_ms of what `f` saw, and the pictures that say so."""
    bar = BARS.get((prog, kind)); rect = NAMES.get((prog, kind), (0, 0, W, T))
    out = {}
    if empty is not None:
        for i in range(len(f.t)):
            if not np.array_equal(f.pic(i), empty): out["window_ms"] = round((f.t[i] - t0) * 1000, 1); break
    for what, r in (("names", rect), ("done", (0, 0, W, T))):
        i = settled(f, r, bar)
        out[what + "_ms"] = round((f.t[i] - t0) * 1000, 1) if not f.over else "over"
        if tag:
            save(f, i, f"/out/pics/{tag}-{what}.png")
            if i: save(f, i - 1, f"/out/pics/{tag}-{what}-prev.png")
    out["pictures"] = len(f.t); out["capture_ms"] = round(f.took * 1000, 1)
    return out


# ---- programs ----

def env(**more):
    e = dict(os.environ, WAYLAND_DISPLAY=SOCK, QT_QPA_PLATFORM="wayland", GDK_BACKEND="wayland", **more)
    e.pop("DISPLAY", None)
    return e


def launch(prog, folder, log=None, **more):
    out = open(log or "/tmp/nest/app.log", "w")
    return subprocess.Popen([*PROG[prog], folder], env=env(**more), stdout=out, stderr=out, start_new_session=True, cwd=H)


def script(code):
    path = "/tmp/script.js"; open(path, "w").write(code)
    bus.call_sync("org.kde.KWin", "/Scripting", "org.kde.kwin.Scripting", "loadScript", GLib.Variant("(ss)", (path, f"s{time.time_ns()}")), None, 0, 5000, None)
    bus.call_sync("org.kde.KWin", "/Scripting", "org.kde.kwin.Scripting", "start", None, None, 0, 5000, None)


def close(a, before):
    script("for (const w of workspace.windowList()) if (w.normalWindow || w.dialog) w.closeWindow();")
    try: a.wait(3)
    except subprocess.TimeoutExpired: pass
    try: os.killpg(a.pid, signal.SIGKILL)
    except OSError: pass
    a.wait()
    # A program that handed over to a copy of itself leaves it behind.
    for p, (comm, _) in ours().items():
        if p not in before and comm in ("explorer", "dolphin", "nautilus", "thunar", "nemo", "pcmanfm-qt", "cosmic-files"):
            try: os.kill(p, signal.SIGKILL)
            except OSError: pass
    time.sleep(0.5)


PARK = (1350, 870)


def settle(still=1.0, limit=LIMIT):
    return watch(limit=limit, still=still)


class Clip(Clipboard):
    """Owns the clipboard with files on it, in the formats that file managers read."""

    def offer(self, paths):
        uris = ["file://" + GLib.Uri.escape_string(p, "/", False) for p in paths]
        self.what = {"text/uri-list": "".join(u + "\r\n" for u in uris), "x-special/gnome-copied-files": "copy\n" + "\n".join(uris),
                     "application/x-kde-cutselection": "0"}
        # create_data_source(id) on the manager, offer(mime) on it, set_selection(source) on the device.
        self.send(4, 0, struct.pack("<I", 7))
        for m in self.what: self.send(7, 0, self.text(m))
        self.send(6, 0, struct.pack("<I", 7))
        self.alive = True
        threading.Thread(target=self.serve, daemon=True).start()

    def serve(self):
        buf, fds = b"", []
        self.s.settimeout(None)
        while self.alive:
            try: data, new, _, _ = socket.recv_fds(self.s, 65536, 16)
            except OSError: return
            if not data: return
            buf += data; fds += new
            while len(buf) >= 8:
                obj, head = struct.unpack_from("<II", buf); size = head >> 16
                if len(buf) < size: break
                body, buf = buf[8:size], buf[size:]
                if obj == 7 and head & 0xFFFF == 0:
                    n = struct.unpack_from("<I", body)[0]; mime = body[4:4 + n - 1].decode(); fd = fds.pop(0)
                    threading.Thread(target=self.hand, args=(fd, self.what.get(mime, "")), daemon=True).start()

    def hand(self, fd, text):
        with os.fdopen(fd, "wb") as f:
            try: f.write(text.encode())
            except OSError: pass

    def stop(self):
        self.alive = False
        try: self.s.shutdown(socket.SHUT_RDWR)
        except OSError: pass


def tap(code, mods=()):
    """A key with no pause in it, so that the first picture can be taken right away."""
    for m in mods: p.send(p.fake, 10, struct.pack("<II", m, 1))
    p.send(p.fake, 10, struct.pack("<II", code, 1)); p.send(p.fake, 10, struct.pack("<II", code, 0))
    for m in reversed(mods): p.send(p.fake, 10, struct.pack("<II", m, 0))


def select(prog, pause=True):
    for step in SELECT.get(prog, [DOWN]):
        if isinstance(step, tuple): p.click(*step); p.move(*PARK)
        elif pause: p.key(step)
        else: tap(step)
        if pause: settle(0.6)


# ---- tests: each does one run and returns its columns ----

def t_now(prog, rnd, tag, big):
    """Enter right behind the key that reaches the folder: nobody has had time to read it ahead."""
    before = ours(); a = open_parent(prog, B + ("/p100k" if big else "/p3k"))
    mid = ours(); t0 = time.monotonic(); select(prog, False); tap(ENTER)
    f = watch(); r = judge(f, t0, prog, tag)
    r["cpu_s"] = round(used(mid), 2); r["pss_own_mb"], r["procs"] = pss(before)
    close(a, before)
    return r


def t_start(prog, rnd, tag):
    before = ours(); empty = np.frombuffer(grab()[0], np.uint8).reshape(T, W, 4).copy()
    more = {}
    if TRACE: more = {"EXPLORER_TRACE": "1"} if prog == "blodo" else {"WAYLAND_DEBUG": "client"}
    wall = time.time(); t0 = time.monotonic(); a = launch(prog, H, f"/out/{tag or 'run'}.log" if TRACE else None, **more)
    f = watch(); r = judge(f, t0, prog, tag, empty=empty)
    if TRACE: r["wall_t0"] = wall
    r["cpu_s"] = round(used(before), 2); r["pss_own_mb"], r["procs"] = pss(before); r["pss_all_mb"] = pss(B0)[0]
    close(a, before)
    return r


def open_parent(prog, parent):
    a = launch(prog, parent); settle(1.5)
    return a


def t_enter(prog, rnd, tag, big):
    parent = B + ("/p100k" if big else "/p3k")
    before = ours(); a = open_parent(prog, parent)
    select(prog)
    if tag: shot_now(f"{tag}-selected")
    mid = ours(); t0 = time.monotonic(); tap(ENTER)
    f = watch(); r = judge(f, t0, prog, tag)
    r["cpu_s"] = round(used(mid), 2); r["pss_own_mb"], r["procs"] = pss(before); r["pss_all_mb"] = pss(B0)[0]
    if big:
        t0 = time.monotonic(); tap(END); f = watch(); e = judge(f, t0, prog, tag and tag + "-end")
        r["end_names_ms"], r["end_done_ms"] = e["names_ms"], e["done_ms"]
        idle = ours(); time.sleep(5); r["idle_cpu_s"] = round(used(idle), 2)
        if rnd < 3:
            # Again once whatever goes on after loading has had time to finish.
            time.sleep(25); idle = ours(); time.sleep(5); r["idle_later_cpu_s"] = round(used(idle), 2)
        p.key(HOME); settle(1.5)
        r.update(wheel(prog, tag))
    close(a, before)
    return r


def wheel(prog, tag):
    p.move(W // 2 + 100, T // 2); settle(1.0)
    before = ours(); seen = []; t0 = time.monotonic()

    def turn():
        for i in range(180):
            d = t0 + i / 60 - time.monotonic()
            if d > 0: time.sleep(d)
            p.wheel(15)
    th = threading.Thread(target=turn); th.start(); last = None
    while time.monotonic() - t0 < 3.0:
        b, t = grab()
        if b != last: seen.append(t - t0); last = b
    th.join(); cpu = used(before)
    seen = [s for s in seen if s <= 3.0]
    # What a 60 Hz screen would have shown: the refreshes at which the picture had changed since the one before.
    shown = len({int(s * 60) for s in seen})
    gaps = [b - a for a, b in zip([0] + seen, seen + [3.0])]
    if tag: shot_now(f"{tag}-wheel")
    p.move(*PARK); settle(1.5)
    return {"wheel_fps": round(min(shown, 180) / 3.0, 1), "wheel_changes": len(seen), "wheel_longest_ms": round(max(gaps) * 1000), "wheel_cpu_s": round(cpu, 2)}


def shot_now(tag):
    Image.frombuffer("RGBA", (W, T), grab()[0], "raw", "RGBA", 0, 1).convert("RGB").save(f"/out/pics/{tag}.png")


def t_search(prog, rnd, tag):
    before = ours(); a = open_parent(prog, B + "/tree")
    p.key(F, (CTRL,)); settle(1.0)
    for c in "zebr": p.key(p.KEYS[c]); time.sleep(0.05)
    t0 = time.monotonic(); tap(p.KEYS["a"])
    for code in SEARCH_END.get(prog, []): tap(code)
    f = watch(); r = judge(f, t0, prog, tag, "search")
    r["cpu_s"] = round(used(before), 2)
    close(a, before)
    return r


def count(folder):
    try: return len(os.listdir(folder))
    except OSError: return 0


def wait_fs(done, progress, limit, nudge=None):
    """Polls until `done`; returns the time. `nudge` is called if nothing has moved after 3 s."""
    start = time.monotonic(); first = progress(); nudged = False
    while True:
        if done(): return time.monotonic(), nudged
        now = time.monotonic()
        if now - start > limit: return None, nudged
        if nudge and not nudged and now - start > 3 and progress() == first: nudge(); nudged = True
        time.sleep(0.05)


def complete(src, dst, names, size):
    if count(dst) < len(names): return False
    try: return all(os.stat(f"{dst}/{n}").st_size == size for n in names)
    except OSError: return False


def held(folder):
    for fd in glob.glob("/proc/[0-9]*/fd/*"):
        try:
            if os.readlink(fd).startswith(folder): return True
        except OSError: pass
    return False


def empty_folder(d):
    for n in os.listdir(d):
        p_ = f"{d}/{n}"
        shutil.rmtree(p_) if os.path.isdir(p_) and not os.path.islink(p_) else os.unlink(p_)


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def t_paste(prog, rnd, tag, big=False):
    base = B + ("/big" if big else "/p10k"); src, dst = base + "/source", base + "/paste here"
    trash = H + "/.local/share/Trash"
    empty_folder(dst); shutil.rmtree(trash, ignore_errors=True); os.sync()
    names = os.listdir(src); size = os.path.getsize(f"{src}/{names[0]}")
    for n in names: digest(f"{src}/{n}")
    quiet()
    before = ours(); a = open_parent(prog, dst)
    clip = Clip(); clip.offer([f"{src}/{n}" for n in sorted(names)]); time.sleep(0.5)
    t0 = time.monotonic(); tap(V, (CTRL,))
    at, _ = wait_fs(lambda: complete(src, dst, names, size) and not (big and held(dst)), lambda: count(dst), LIMIT)
    r = {"paste_s": round(at - t0, 3) if at else "over", "pasted": count(dst)}
    if tag: shot_now(f"{tag}-pasted")
    r["paste_ok"] = sum(os.path.exists(f"{dst}/{n}") and digest(f"{dst}/{n}") == digest(f"{src}/{n}") for n in names)
    clip.stop()
    if not big and at:
        settle(1.5)
        p.key(A, (CTRL,)); settle(1.5)
        if tag: shot_now(f"{tag}-all")

        def yes():
            if tag: shot_now(f"{tag}-asked")
            p.key(ENTER)
        t0 = time.monotonic(); tap(DEL)
        at, asked = wait_fs(lambda: count(dst) == 0 and count(trash + "/files") >= len(names), lambda: count(dst), LIMIT, yes)
        r.update(trash_s=round(at - t0, 3) if at else "over", trashed=count(trash + "/files"), asked=int(asked))
        if tag: settle(1.5); shot_now(f"{tag}-trashed")
    close(a, before)
    empty_folder(dst); shutil.rmtree(trash, ignore_errors=True); os.sync()
    return r


def t_photos(prog, rnd, tag):
    r = {}
    for d in ("thumbnails", "explorer", "blodo", "cosmic-files", "nemo", "nautilus", "Thunar", "pcmanfm-qt", "dolphin", "kio_thumbnail"):
        shutil.rmtree(f"{H}/.cache/{d}", ignore_errors=True)
    for turn in ("cold", "warm"):
        before = ours(); a = open_parent(prog, B + "/photos")
        t0 = time.monotonic(); select(prog, False); tap(ENTER)
        f = watch(still=3.0); e = judge(f, t0, prog, tag and f"{tag}-{turn}", "photos")
        r[turn + "_ms"] = e["done_ms"]
        if turn == "cold": r["pss_own_mb"], r["procs"] = pss(before); r["pss_all_mb"] = pss(B0)[0]
        close(a, before); time.sleep(1)
    r["thumbs_saved"] = len(glob.glob(H + "/.cache/thumbnails/*/*"))
    return r


def cpu_of(pid, sec):
    a = sum(v[1] for p_, v in ours().items() if p_ == pid); time.sleep(sec)
    return round((sum(v[1] for p_, v in ours().items() if p_ == pid) - a) / sec, 2)


def t_diag(prog, rnd, tag):
    """Not a measure: whether it draws with the GPU, and what it does when nobody touches it."""
    before = ours(); a = open_parent(prog, B + "/p100k/hundred thousand"); time.sleep(10)
    maps = open(f"/proc/{a.pid}/maps").read()
    libs = sorted({l.split("/")[-1].split(".so")[0] for l in maps.split("\n") if any(k_ in l for k_ in ("vulkan_", "libvulkan", "libgallium", "libEGL", "swrast", "lvp", "nvidia", "libGLX"))})
    nodes = sorted({os.readlink(f) for f in glob.glob(f"/proc/{a.pid}/fd/*") if os.path.exists(f) and "/dri/" in os.readlink(f)})
    print("DIAG", prog, "gpu libs:", libs, "nodes:", nodes, flush=True)
    print("DIAG", prog, "cpu cores when still:", cpu_of(a.pid, 5), flush=True)
    def threads():
        out = {}
        for d in glob.glob(f"/proc/{a.pid}/task/*"):
            x = open(d + "/stat").read(); f = x[x.rindex(")") + 2:].split()
            out[d.split("/")[-1]] = (x[x.index("(") + 1:x.rindex(")")], int(f[11]), int(f[12]))
        return out
    if os.environ.get("STRACE"):
        x = threads(); c = sum(v[1] for v in ours().values()); time.sleep(3); y = threads()
        for t_, v in y.items():
            du, ds = v[1] - x.get(t_, (0, 0, 0))[1], v[2] - x.get(t_, (0, 0, 0))[2]
            if du + ds: print("DIAG", prog, "thread", v[0], "user ticks", du, "system ticks", ds, flush=True)
        print("DIAG", prog, "children:", sorted(v[0] for k_, v in ours().items() if k_ not in before), flush=True)
        close(a, before); return {}
    shot_now("diag-" + prog)
    close(a, before)
    return {}


TESTS = {"now3k": lambda *a: t_now(*a, False), "now100k": lambda *a: t_now(*a, True), "diag": t_diag, "start": t_start, "enter3k": lambda *a: t_enter(*a, False), "enter100k": lambda *a: t_enter(*a, True), "search": t_search,
         "paste10k": t_paste, "big": lambda *a: t_paste(*a, big=True), "photos": t_photos}
SELECT, SEARCH_END = {}, {}
exec(open("/opt/guiones/keys.py").read()) if os.path.exists("/opt/guiones/keys.py") else None

test, rounds, progs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
open("/tmp/nest/config/kwinrulesrc", "w").write("[General]\ncount=1\nrules=1\n\n[1]\nDescription=size\nposition=0,0\npositionrule=2\nsize=1280,800\nsizerule=2\ntypes=1\n")
# The compositor's own window animations, only its own: every program keeps its animations.
open("/tmp/nest/config/kdeglobals", "w").write("[KDE]\nAnimationDurationFactor=0\n")
open("/tmp/nest/config/kwinrc", "w").write("[Plugins]\nfadeEnabled=false\nscaleEnabled=false\nfadingpopupsEnabled=false\n")
k = kwin(1360, 880)
try:
    subprocess.run(["dbus-update-activation-environment", f"WAYLAND_DISPLAY={SOCK}", "QT_QPA_PLATFORM=wayland", "XDG_CURRENT_DESKTOP=KDE"])
    bus = Gio.bus_get_sync(Gio.BusType.SESSION)
    p = Pretend(); p.move(*PARK)
    time.sleep(2)
    B0 = ours()
    for prog in progs:
        for _ in range(2):
            before = ours(); a = launch(prog, H); settle(1.5, 30); close(a, before)
    fields, rows = [], []
    for rnd in range(rounds):
        order = progs[rnd % len(progs):] + progs[:rnd % len(progs)]
        for n, prog in enumerate(order):
            noisy = quiet()
            tag = f"{test}-{prog}" + ("" if rnd == 0 else f"-r{rnd}") if (rnd == 0 or CALIB) else ""
            row = {"test": test, "program": prog, "round": rnd + 1, "order": n + 1, "noisy": int(noisy)}
            try:
                row.update(TESTS[test](prog, rnd, tag))
            except Exception as e:
                import traceback; traceback.print_exc()
                row["error"] = repr(e)[:200]
                script("for (const w of workspace.windowList()) w.closeWindow();"); time.sleep(2)
            rows.append(row)
            fields += [k_ for k_ in row if k_ not in fields]
            with open(f"/out/{test}.csv", "w", newline="") as out:
                w = csv.DictWriter(out, fields); w.writeheader(); w.writerows(rows)
            print("ROW", " ".join(f"{k_}={v}" for k_, v in row.items() if k_ != "procs"), flush=True)
finally:
    k.terminate(); k.wait(5)
