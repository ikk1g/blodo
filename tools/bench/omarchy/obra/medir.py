#!/usr/bin/python3
"""medir.sh PROGRAMA PRUEBA RONDAS [PROGRAMA2]
PROGRAMA: base | flea | maia | ruta a un binario de Blodo dentro de ~/.cache/explorer-medidas
PRUEBA:   normal | 100k | 100k-memoria | videos | buscar | gpu | inactivo
Salida virtual propia a 240 Hz, HOME y D-Bus propios (bwrap). Nombres: capturando solo unas filas."""
import os, sys, time, json, threading, shutil, socket, subprocess, re, statistics as st, csv
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(HERE)
sys.path.insert(0, HERE); import bench as B

TESTS = {'normal': ('normal', r'informe|Document|Fotos|Musica|Proyect'), '100k': ('100k', r'fichero'),
         '100k-memoria': ('100k', r'fichero'), 'videos': ('media', r'clip'), 'buscar': ('search', r'zanahoria.{0,2}\d'),
         'gpu': ('normal', r'informe|Document|Fotos|Musica|Proyect'), 'inactivo': ('normal', r'informe|Document|Fotos|Musica|Proyect')}
OUT = 'MEDIR'

def resolve(name, test):
    if name in ('flea', 'maia'):
        if test == 'videos' and name == 'maia':
            sys.exit('maia: no hay forma de fijarle la cuadrícula desde su HOME de prueba')
        return name, name
    path = W + '/obra/base/blodo' if name == 'base' else os.path.abspath(name)
    if not path.startswith(W + '/') or not os.access(path, os.X_OK):
        sys.exit(f'{name}: tiene que ser un binario ejecutable dentro de {W}')
    key = 'blodo:' + os.path.relpath(path, W).replace('/', '_')
    B.APPS[key] = [path]
    return key, name

def seed(key, test):
    """HOME de partida: ajustes mínimos; las cachés de sombreadores se añaden tras el primer arranque."""
    d = f'{W}/obra/semillas/{key}-{test}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    kind = 'blodo' if key.startswith('blodo') else key
    base = W + ('/seedg/' if test == 'videos' else '/seed/') + kind
    if test == 'videos' or kind == 'maia':
        if os.path.isdir(base):
            shutil.copytree(base, d, dirs_exist_ok=True)
    return d

def keep_caches(d):
    h = W + '/run/h/.cache'
    for c in ['mesa_shader_cache', 'radv_builtin_shaders', 'rune/pipeline-cache', 'gpui-wgpu']:
        if os.path.isdir(f'{h}/{c}'):
            shutil.copytree(f'{h}/{c}', f'{d}/.cache/{c}', dirs_exist_ok=True)

def part(g):
    b = subprocess.run(['grim', '-g', g, '-t', 'ppm', '-'], capture_output=True, check=True).stdout
    return b[b.index(b'255\n') + 4:]

def do_search(addr):
    B.send(addr, 'CTRL', 'f'); time.sleep(.15)
    for ch in 'zanahoria':
        B.send(addr, '', ch)

def launch(key, test, sd):
    os.environ['SEED'] = os.path.relpath(sd, W)
    B.SEEDDIR = sd
    return B.launch(key, B.DIRS[TESTS[test][0]])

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
            do_search(c['address']); time.sleep(3)
        elif test == 'videos':
            time.sleep(3)
        x, y = c['at']; w, h = c['size']
        px = (int((x - B.OX) * 1.6), int(y * 1.6), int(w * 1.6), int(h * 1.6))
        img = W + '/run/ref.png'
        B.save(B.crop(B.grab(), px), px, img)
        tsv = subprocess.run(['tesseract', img, 'stdout', '--psm', '11', 'tsv'], capture_output=True, text=True).stdout
        hit = [l.split('\t') for l in tsv.splitlines()[1:]]
        hit = [tuple(map(int, f[6:10])) for f in hit if len(f) == 12 and re.search(TESTS[test][1], f[11], re.I)]
        hit = sorted((r for r in hit if r[0] > 150 and r[1] > 110), key=lambda r: (r[1], r[0]))
        if not hit:
            raise RuntimeError(f'{key}: el OCR no encuentra nombres; ver {img}')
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

def watch_for(t0, regions, limit=10):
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

def once(key, test, sd, regions):
    r = {}
    if test == 'videos':
        base = B.grab(); t0 = time.time()
        p = launch(key, test, sd)
        try:
            names, step = watch_for(t0, regions)
            w = B.Watch(p, t0); last, tr, to = w.until_quiet(quiet=2.0, limit=60)
            r.update(nombres_ms=names[0], acabado_ms=(last - t0) * 1000, paso_ms=step)
            r.update(cpu_s=B.cpu(tr), pss_mb=B.pss(tr))
        finally:
            B.stop(p)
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
        if test in ('gpu', 'inactivo'):
            if state['ms'] is None:
                raise RuntimeError('no apareció ventana (mira run/<programa>.log)')
            settle(p)
            time.sleep(3 if test == 'gpu' else 10)
            tr = B.tree(p.pid)
            r['pss_mb'] = B.pss(tr)
            if test == 'gpu':
                r['gpu_residente_mb'] = gpu_mb(tr)
            else:
                r['privado_sucio_mb'], r['rss_mb'] = detail(tr)
        elif test == 'buscar':
            settle(p, quiet=.6)
            c = window(); before = B.cpu(B.tree(p.pid))
            t1 = time.time(); do_search(c['address'])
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
    B.hy('eval', f'hl.window_rule({{name="medir", enabled=true, match={{class=".*([Ff]lea|[Bb]lodo|[Ee]xplorer|[Mm]aia).*"}}, workspace="{B.WS} silent", no_anim=true}})')

def teardown():
    B.hy('eval', 'hl.window_rule({name="medir", enabled=false})')
    B.hy('output', 'remove', OUT)

def main():
    if len(sys.argv) < 4 or sys.argv[2] not in TESTS:
        sys.exit(__doc__)
    test, n = sys.argv[2], int(sys.argv[3])
    progs = [resolve(x, test) for x in [sys.argv[1]] + sys.argv[4:5]]
    keys = [k for k, _ in progs]
    if len(keys) == 2 and keys[0] == keys[1]:
        # A contra A: mismo binario como dos participantes distintos.
        B.APPS[keys[0] + '#2'] = B.APPS[keys[0]]; keys[1] = keys[0] + '#2'
        progs[1] = (keys[1], progs[1][1] + ' (2)')
    label = dict(zip(keys, [l for _, l in progs]))
    setup_output()
    res = {k: [] for k in keys}
    try:
        wait_idle()
        sd = {k: seed(k, test) for k in keys}
        ref = {k: reference(k, test, sd[k]) for k in keys}
        for i in range(n):
            for k in (keys if i % 2 == 0 else keys[::-1]):
                wait_idle() if i % 5 == 0 else None
                r = once(k, test, sd[k], ref[k]); res[k].append(r)
                print(f'  {i+1:>2} {label[k]}: ' + ' '.join(f'{a}={v:.3g}' for a, v in r.items() if v is not None), flush=True)
    finally:
        teardown()
    os.makedirs(W + '/obra/medidas', exist_ok=True)
    out = f"{W}/obra/medidas/{time.strftime('%H%M%S')}-{test}.csv"
    cols = list(dict.fromkeys(c for v in res.values() for r in v for c in r))
    with open(out, 'w') as f:
        c = csv.writer(f, lineterminator='\n'); c.writerow(['programa', 'ronda'] + cols)
        for k in keys:
            for i, r in enumerate(res[k]):
                c.writerow([label[k], i + 1] + [f"{r[x]:.3f}" if r.get(x) is not None else '' for x in cols])
    print(f'\n{test}, {n} rondas (mediana [mín-máx])')
    for x in cols:
        cells = []
        for k in keys:
            v = [r[x] for r in res[k] if r.get(x) is not None]
            fmt = (lambda a: f'{a:.3f}') if x == 'cpu_s' else (lambda a: f'{a:.1f}')
            cells.append(f'{label[k]}: {fmt(st.median(v))} [{fmt(min(v))}-{fmt(max(v))}]' + (f' n={len(v)}' if len(v) != n else '') if v else f'{label[k]}: —')
        print(f'  {x:<17} ' + '   |   '.join(cells))
    print('CSV:', out)

if __name__ == '__main__':
    main()
