#!/usr/bin/python3
"""medir.sh TEST ROUNDS PROGRAM...
PROGRAM: blodo | blodo-main | flea | maia | strata | openxplorer | folio
TEST:    normal | 100k | videos | buscar | gpu
Same method for every program: own virtual output at 240 Hz, own HOME and D-Bus (bwrap), the moment
"names" is taken from captures of a few rows located by OCR during a warm-up run. Order rotates each round."""
import os, sys, time, json, threading, shutil, socket, subprocess, re, statistics as st, csv
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); import bench as B

TESTS = {'normal': ('normal', r'informe|Document|Fotos|Musica|Proyect'), '100k': ('100k', r'fichero'),
         '100k-memoria': ('100k', r'fichero'), 'videos': ('media', r'clip'), 'rotos': ('rotos', r'clip'), 'buscar': ('search', r'zanahoria.{0,2}\d'),
         'gpu': ('normal', r'informe|Document|Fotos|Musica|Proyect'), 'inactivo': ('normal', r'informe|Document|Fotos|Musica|Proyect'),
         'gpu-fotos': ('media', r'clip')}
OUT = 'MEDIR'

BINARIES = {'blodo': W + '/obra/arboles/final/blodo', 'blodo-main': W + '/obra/arboles/thumbs-main/blodo'}
KEYS = {'openxplorer': 'openx'}

def resolve(name):
    """Returns the key in bench.APPS and the kind of seed it starts from."""
    if name in BINARIES:
        B.APPS[name] = [BINARIES[name]]
        return name, 'blodo'
    key = KEYS.get(name, name)
    return key, key

def seed(key, kind, test):
    """Starting HOME: the settings of the first comparison; shader caches are added after the warm-up run."""
    d = f'{W}/obra/semillas/final-{key}-{test}'; shutil.rmtree(d, ignore_errors=True)
    base = W + ('/seedg/' if test == 'videos' else '/seed/') + kind
    if os.path.isdir(base):
        shutil.copytree(base, d)
    os.makedirs(d, exist_ok=True)
    return d

def keep_caches(d):
    h = W + '/run/h/.cache'
    for c in ['mesa_shader_cache', 'radv_builtin_shaders', 'rune/pipeline-cache', 'gpui-wgpu', 'fontconfig',
              'qtshadercache-x86_64-little_endian-lp64', 'gtk-4.0']:
        if os.path.isdir(f'{h}/{c}'):
            shutil.copytree(f'{h}/{c}', f'{d}/.cache/{c}', dirs_exist_ok=True)

def part(g):
    b = subprocess.run(['grim', '-g', g, '-t', 'ppm', '-'], capture_output=True, check=True).stdout
    return b[b.index(b'255\n') + 4:]

def do_search(key, addr):
    # The same keys as in the first comparison: Maia searches subfolders after ctrl e, OpenXplorer on Return.
    for k in (['e', 'f'] if key == 'maia' else ['f']):
        B.send(addr, 'CTRL', k)
    time.sleep(.15)
    for ch in 'zanahoria':
        B.send(addr, '', ch)
    if key == 'openx':
        B.send(addr, '', 'Return')

def wgpu_libs(p):
    got = set()
    for pid in B.tree(p.pid):
        try:
            got |= {l.split()[-1] for l in open(f'/proc/{pid}/maps') if 'libwgpu' in l}
        except OSError:
            pass
    return sorted(x.replace(W + '/', '') for x in got)

def launch(key, test, sd):
    os.environ['SEED'] = os.path.relpath(sd, W)
    B.SEEDDIR = sd
    return B.launch(key, B.DIRS.get(TESTS[test][0], W + '/data/rotos'))

def window():
    for _ in range(400):
        c = B.clients()
        if c:
            return c[0]
        time.sleep(.02)
    raise RuntimeError('no apareció ventana (mira run/<programa>.log)')

def reference(key, test, sd):
    """Un arranque de calentamiento: deja cachés y localiza por OCR las filas que se vigilarán."""
    p = launch(key, test, sd)
    try:
        time.sleep(1.5); c = window()
        if test == 'buscar':
            do_search(key, c['address']); time.sleep(3)
        elif test in ('videos', 'rotos'):
            time.sleep(3)
        print(f'  {key}: libwgpu loaded: {wgpu_libs(p) or "none"}', flush=True)
        start = time.time()
        while True:
            x, y = c['at']; w, h = c['size']
            px = (int((x - B.OX) * 1.6), int(y * 1.6), int(w * 1.6), int(h * 1.6))
            img = f'{W}/run/ref-{key}-{test}.png'
            B.save(B.crop(B.grab(), px), px, img)
            tsv = subprocess.run(['tesseract', img, 'stdout', '--psm', '11', 'tsv'], capture_output=True, text=True).stdout
            hit = [l.split('\t') for l in tsv.splitlines()[1:]]
            hit = [tuple(map(int, f[6:10])) for f in hit if len(f) == 12 and re.search(TESTS[test][1], f[11], re.I)]
            hit = sorted((r for r in hit if r[0] > 150 and r[1] > 110), key=lambda r: (r[1], r[0]))
            if hit or time.time() - start > 30:
                break
            time.sleep(2); c = window()
        if not hit:
            raise RuntimeError(f'OCR finds no names after 30 s (run/ref.png)')
        groups = [hit[:1], hit[-1:]] if test == 'buscar' else [hit[1:4] or hit[:3]]
        out = []
        for rows in groups:
            x0 = min(r[0] for r in rows); y0 = min(r[1] for r in rows)
            x1 = max(r[0] + r[2] for r in rows); y1 = max(r[1] + r[3] for r in rows)
            g = f'{int(x + x0 / 1.6)},{int(y + y0 / 1.6)} {max(1, int((x1 - x0) / 1.6))}x{max(1, int((y1 - y0) / 1.6))}'
            ref = part(g)
            pix = [ref[i:i + 3] for i in range(0, len(ref), 3)]
            bg = max(set(pix), key=pix.count)
            ink = [i for i in range(0, len(ref), 3) if abs(ref[i + 1] - bg[1]) > 50]
            out.append((g, ref, ink))
        keep_caches(sd)
        return out
    finally:
        B.stop(p)

def seen(f, ref, ink):
    return len(ink) and sum(abs(f[i + 1] - ref[i + 1]) < 30 for i in ink) >= .8 * len(ink)

def watch_for(t0, regions, limit=30):
    """Milisegundos desde t0 hasta que cada región queda como en la referencia, y el paso de captura.
    Un solo capturador: solapar varios retrasa a algunos programas (Flea +48 ms con tres)."""
    got = [None] * len(regions); gaps = []
    for i, (g, ref, ink) in enumerate(regions):
        starts = []; hits = []; lock = threading.Lock(); done = threading.Event()
        def worker(delay):
            time.sleep(delay)
            while not done.is_set() and time.time() - t0 < limit:
                a = time.time(); f = part(g); e = time.time()
                with lock:
                    starts.append(a)
                    if seen(f, ref, ink):
                        hits.append((a, e)); done.set()
        ts = [threading.Thread(target=worker, args=(d,)) for d in (0,)]
        for t in ts: t.start()
        for t in ts: t.join()
        if hits:
            a, e = min(hits); got[i] = ((a + e) / 2 - t0) * 1000
        x = sorted(starts)
        gaps += [(v - u) * 1000 for u, v in zip(x, x[1:])]
    return got, st.median(gaps) if gaps else None

def settle(p, quiet=1.0, limit=40):
    hist = []; start = time.time()
    while time.time() - start < limit:
        t = time.time(); tr = B.tree(p.pid); hist.append((t, B.cpu(tr)))
        old = [c for tt, c in hist if tt <= t - quiet]
        if old and hist[-1][1] - old[-1] <= .02:
            return tr
        time.sleep(.2)
    return B.tree(p.pid)

def detail(tr):
    tot = {'Private_Dirty': 0, 'Rss': 0}
    for pid, v in tr.items():
        if v[1] in B.SKIP:
            continue
        try:
            txt = open(f'/proc/{pid}/smaps_rollup').read()
        except OSError:
            continue
        for k in tot:
            tot[k] += int(re.search(rf'^{k}:\s+(\d+)', txt, re.M)[1])
    return tot['Private_Dirty'] / 1024, tot['Rss'] / 1024

def openwindow_socket():
    s = socket.socket(socket.AF_UNIX)
    s.connect(f"{os.environ['XDG_RUNTIME_DIR']}/hypr/{os.environ['HYPRLAND_INSTANCE_SIGNATURE']}/.socket2.sock")
    s.setblocking(False)
    return s

def event_ms(s, t0, state):
    try:
        while True:
            d = s.recv(65536)
            if not d:
                break
            state['buf'] += d
            if state['ms'] is None and b'openwindow>>' in state['buf']:
                state['ms'] = (time.time() - t0) * 1000
    except BlockingIOError:
        pass

def gpu_mb(tr):
    """Memoria de la gráfica residente (drm-resident-*), contando cada cliente DRM una vez."""
    clients = {}
    for pid, v in tr.items():
        if v[1] in B.SKIP:
            continue
        try:
            fds = os.listdir(f'/proc/{pid}/fdinfo')
        except OSError:
            continue
        for fd in fds:
            try:
                t = open(f'/proc/{pid}/fdinfo/{fd}').read()
            except OSError:
                continue
            c = re.search(r'drm-client-id:\s+(\d+)', t)
            if not c:
                continue
            unit = {'': 1, 'KiB': 1024, 'MiB': 1024 ** 2, 'GiB': 1024 ** 3}
            clients[c[1]] = {k: int(n) * unit[u] for k, n, u in
                             re.findall(r'^drm-resident-(\w+):\s+(\d+)[ \t]*(KiB|MiB|GiB)?', t, re.M)}
    if not clients:
        return None
    return sum(sum(d.values()) for d in clients.values()) / 1024 ** 2

class Peak(threading.Thread):
    """Pico de PSS de los ffmpeg/ffprobe y de todo el programa, muestreando cada 50 ms."""
    def __init__(self, p):
        super().__init__(daemon=True); self.p = p; self.end = threading.Event(); self.ff = 0; self.all = 0; self.n = 0
    def run(self):
        while not self.end.wait(.05):
            ff = total = count = 0
            for pid, v in B.tree(self.p.pid).items():
                if v[1] in B.SKIP:
                    continue
                try:
                    m = int(re.search(r'^Pss:\s+(\d+)', open(f'/proc/{pid}/smaps_rollup').read(), re.M)[1]) / 1024
                except (OSError, TypeError):
                    continue
                total += m
                if v[1].startswith(('ffmpeg', 'ffprobe')):
                    ff += m; count += 1
            self.ff = max(self.ff, ff); self.all = max(self.all, total); self.n = max(self.n, count)

def once(key, test, sd, regions):
    r = {}
    if test == 'videos':
        t0 = time.time(); p = launch(key, test, sd)
        peak = Peak(p); peak.start()
        try:
            names, step = watch_for(t0, regions)
            w = B.Watch(p, t0); last, tr, to = w.until_quiet(quiet=2.0, limit=60)
            r.update(nombres_ms=names[0], acabado_ms=(last - t0) * 1000, paso_ms=step)
            r.update(cpu_s=B.cpu(tr), pss_mb=B.pss(tr))
            peak.end.set(); peak.join()
            r.update(pico_ffmpeg_mb=peak.ff, ffmpeg_a_la_vez=peak.n, pico_total_mb=peak.all)
            os.makedirs(W + '/obra/capturas', exist_ok=True)
            if w.frames:
                B.save(w.frames[-1][1], w.rect, f"{W}/obra/capturas/final-{test}-{key}.png")
        finally:
            peak.end.set(); B.stop(p)
        return r
    s = openwindow_socket(); state = {'buf': b'', 'ms': None}
    t0 = time.time(); p = launch(key, test, sd)
    try:
        for _ in range(2000):
            event_ms(s, t0, state)
            if state['ms'] is not None or time.time() - t0 > 10:
                break
            time.sleep(.001)
        r['ventana_ms'] = state['ms']
        if test in ('gpu', 'gpu-fotos', 'inactivo'):
            if state['ms'] is None:
                raise RuntimeError('no apareció ventana (mira run/<programa>.log)')
            settle(p)
            time.sleep(3 if test in ('gpu', 'gpu-fotos') else 10)
            tr = B.tree(p.pid)
            r['pss_mb'] = B.pss(tr)
            if test in ('gpu', 'gpu-fotos'):
                r['gpu_residente_mb'] = gpu_mb(tr)
            else:
                r['privado_sucio_mb'], r['rss_mb'] = detail(tr)
        elif test == 'buscar':
            settle(p, quiet=.6)
            c = window(); before = B.cpu(B.tree(p.pid))
            t1 = time.time(); do_search(key, c['address'])
            got, step = watch_for(t1, regions)
            tr = settle(p)
            r.update(primero_ms=got[0], completo_ms=got[1], cpu_s=B.cpu(tr) - before, pss_mb=B.pss(tr), paso_ms=step)
        else:
            got, step = watch_for(t0, regions)
            tr = settle(p)
            r.update(nombres_ms=got[0], paso_ms=step)
            if test == '100k-memoria':
                time.sleep(4); tr = B.tree(p.pid)
                r['privado_sucio_mb'], r['rss_mb'] = detail(tr)
            r.update(cpu_s=B.cpu(tr), pss_mb=B.pss(tr))
    finally:
        B.stop(p); s.close()
    return r

def busy():
    def snap():
        v = list(map(int, open('/proc/stat').readline().split()[1:]))
        return sum(v), v[3] + v[4]
    a = snap(); time.sleep(1); b = snap()
    return 1 - (b[1] - a[1]) / (b[0] - a[0])

def wait_idle():
    start = time.time()
    while (u := busy()) > .15:
        if time.time() - start > 900:
            sys.exit('la máquina sigue ocupada tras 15 min')
        print(f'  esperando: CPU al {u:.0%}', flush=True); time.sleep(5)

def setup_output():
    B.hy('eval', f'hl.monitor({{output="{OUT}", mode="1920x1200@240", position="4000x0", scale=1.6, mirror=""}})')
    B.hy('output', 'create', 'headless', OUT)
    for _ in range(50):
        m = [m for m in json.loads(B.hy('monitors', '-j')) if m['name'] == OUT]
        if m:
            break
        time.sleep(.1)
    else:
        sys.exit('no se pudo crear la salida virtual')
    B.OUT = OUT; B.OX = m[0]['x']; B.WS = m[0]['activeWorkspace']['id']
    B.hy('eval', f'hl.window_rule({{name="medir", enabled=true, match={{class=".*([Ff]lea|[Bb]lodo|[Xx]plorer|[Mm]aia|[Ss]trata|[Ff]olio|[Ww]inspace).*"}}, workspace="{B.WS} silent", no_anim=true}})')

def teardown():
    B.hy('eval', 'hl.window_rule({name="medir", enabled=false})')
    B.hy('output', 'remove', OUT)

def main():
    if len(sys.argv) < 4 or sys.argv[1] not in TESTS:
        sys.exit(__doc__)
    test, n, names = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    out = f'{HERE}/csv/{test}.csv'
    progs = {x: resolve(x) for x in names}
    res = {x: [] for x in names}
    failed = {}

    def write():
        cols = list(dict.fromkeys(c for v in res.values() for r in v for c in r))
        with open(out, 'w') as f:
            c = csv.writer(f, lineterminator='\n'); c.writerow(['program', 'round'] + cols)
            for x in names:
                for i, r in enumerate(res[x]):
                    c.writerow([x, i + 1] + ['' if r.get(k) is None else f'{r[k]:.3f}' for k in cols])
        return cols

    setup_output()
    try:
        wait_idle()
        sd, ref = {}, {}
        for x, (key, kind) in progs.items():
            try:
                sd[x] = seed(key, kind, test); ref[x] = reference(key, test, sd[x])
            except Exception as e:
                failed[x] = f'warm-up: {e}'; print(f'  {x}: {failed[x]}', flush=True)
        live = [x for x in names if x in ref]
        for i in range(n):
            k = i % len(live)
            wait_idle()
            for x in live[k:] + live[:k]:
                try:
                    r = once(progs[x][0], test, sd[x], ref[x])
                except Exception as e:
                    print(f'  {i+1} {x}: FAILED {e}', flush=True); r = {}
                res[x].append(r); write()
                print(f'  {i+1:>2} {x}: ' + ' '.join(f'{a}={v:.3g}' for a, v in r.items() if v is not None), flush=True)
    finally:
        teardown()
    cols = write()
    print(f'\n{test}, {n} rounds: median [min-max]')
    for x in names:
        cells = []
        for col in cols:
            v = [r[col] for r in res[x] if r.get(col) is not None]
            fmt = (lambda a: f'{a:.3f}') if col == 'cpu_s' else (lambda a: f'{a:.1f}')
            cells.append(f'{col}={fmt(st.median(v))} [{fmt(min(v))}-{fmt(max(v))}] n={len(v)}' if v else f'{col}=-')
        print(f'  {x}: ' + ('; '.join(cells) if cells else failed.get(x, '-')))

if __name__ == '__main__':
    main()
