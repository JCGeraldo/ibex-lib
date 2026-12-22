#!/usr/bin/env python3
"""Tabla del barrido de instancias largas: por instancia y configuracion, estado, celdas y cota inferior al corte, y el
cambio de la cota inferior de cada opcion respecto de su cierre sin opciones, como fraccion de la brecha de referencia
(mejor cota superior conocida menos la cota inferior sin opciones). Positivo = la cota sube (mejor)."""
import csv, collections, os, math
H = os.path.dirname(os.path.abspath(__file__))
d = collections.defaultdict(dict)
for e in ('e1', 'e2'):
    for r in csv.DictReader(open(os.path.join(H, e, 'opt.csv'))): d[r['instancia']][r['config']] = r
C = ['exact', 'q2kn', 'q2kn_s6', 'q2kn_flat', 'q2pr', 'q2pr_s6', 'q2pr_linflat', 'q2pr_todo']
fl = lambda s: float(s) if s not in ('', None) else float('nan')
print('== estado, celdas (miles) y cota inferior al corte')
print('%-11s %s' % ('instancia', ' '.join('%20s' % c for c in C)))
for i in sorted(d):
    print('%-11s %s' % (i, ' '.join('%20s' % ('%s %5.0fk %.7g' % ('ok' if d[i][c]['estado'] == 'SUCCESS' else 'T ', int(d[i][c]['celdas']) / 1000, fl(d[i][c]['f_lb']))) for c in C)))
print('\n== cambio de la cota inferior respecto del cierre sin opciones, en % de la brecha (mejor f_ub conocida - f_lb sin opciones); "celdas" si las dos resuelven')
P = [('q2kn_s6', 'q2kn'), ('q2kn_flat', 'q2kn'), ('q2pr_s6', 'q2pr'), ('q2pr_linflat', 'q2pr'), ('q2pr_todo', 'q2pr')]
print('%-11s %10s  %s' % ('instancia', 'brecha', ' '.join('%14s' % a for a, _ in P)))
cnt = {a: [0, 0, 0] for a, _ in P}
for i in sorted(d):
    ub = min([fl(r['f_ub']) for r in d[i].values() if math.isfinite(fl(r['f_ub']))] or [float('nan')])
    out = []; gap0 = None
    for a, b in P:
        ra, rb = d[i][a], d[i][b]; gap = ub - fl(rb['f_lb']); gap0 = gap if gap0 is None else gap0
        if ra['estado'] == 'SUCCESS' and rb['estado'] == 'SUCCESS':
            q = int(ra['celdas']) / int(rb['celdas']); out.append('celdas %.3f' % q); cnt[a][0 if q < 0.99 else 2 if q > 1.01 else 1] += 1; continue
        if not math.isfinite(gap) or gap <= 0: out.append('sin f_ub'); continue
        x = 100 * (fl(ra['f_lb']) - fl(rb['f_lb'])) / gap; out.append('%+.1f' % x); cnt[a][0 if x > 1 else 2 if x < -1 else 1] += 1
    print('%-11s %10.4g  %s' % (i, gap0, ' '.join('%14s' % o for o in out)))
print('%-11s %10s  %s' % ('mejor/igual/peor (1 %)', '', ' '.join('%14s' % ('%d / %d / %d' % tuple(cnt[a])) for a, _ in P)))
