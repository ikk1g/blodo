#!/usr/bin/python3
"""Mediana [min-max] por prueba y programa, en tablas Markdown."""
import csv, os, statistics as st
W = os.path.expanduser('~/.cache/explorer-medidas/omarchy')
T = {'rejilla': '2.000 fotos y vídeos en cuadrícula, sin miniaturas en caché', 'arranque': 'Arranque en carpeta normal (35 entradas)', '100k': '100.000 ficheros vacíos',
      'busqueda': 'Búsqueda en árbol de 100.000'}
for name, title in T.items():
    f = f'{W}/{name}.csv'
    if not os.path.exists(f):
        continue
    rows = list(csv.DictReader(open(f)))
    cols = (['primero_ms', 'completo_ms'] if name == 'busqueda' else ['ventana_ms', 'nombres_ms', 'terminado_ms']) + ['cpu_s', 'pss_mb']
    head = {'primero_ms': 'Primer resultado (ms)', 'completo_ms': 'Completo (ms)', 'ventana_ms': 'Ventana (ms)',
            'nombres_ms': 'Nombres (ms)', 'terminado_ms': 'Todo quieto (ms)', 'cpu_s': 'CPU (s)', 'pss_mb': 'PSS (MB)'}
    print(f'\n### {title}\n| Programa | ' + ' | '.join(head[c] for c in cols) + ' | Rondas | Avisos |')
    print('|---' * (len(cols) + 3) + '|')
    apps = list(dict.fromkeys(r['programa'] for r in rows))
    def med(a):
        v = [float(r[cols[0] if name == 'busqueda' else 'nombres_ms']) for r in rows if r['programa'] == a and r[cols[0] if name == 'busqueda' else 'nombres_ms']]
        return st.median(v) if v else 1e12
    for a in sorted(apps, key=med):
        rs = [r for r in rows if r['programa'] == a]
        cells = []
        for c in cols:
            v = [float(r[c]) for r in rs if r[c]]
            fmt = (lambda x: f'{x:.2f}') if c == 'cpu_s' else (lambda x: f'{x:.0f}')
            cells.append(f'{fmt(st.median(v))} [{fmt(min(v))}-{fmt(max(v))}]' + ('' if len(v) == len(rs) else f' ({len(v)})') if v else '—')
        notes = sorted({r['nota'] for r in rs if r['nota']})
        print(f'| {a} | ' + ' | '.join(cells) + f' | {len(rs)} | {", ".join(notes)} |')
