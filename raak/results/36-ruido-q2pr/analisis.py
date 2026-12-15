#!/usr/bin/env python3
"""Ruido de la busqueda frente al efecto de q2pr. Cada instancia se corre con q2kn y con q2pr, cada uno con cinco
holguras relativas extra en la fila (0, 1e-14, 1e-13, 1e-12, 1e-11). uso: python3 analisis.py"""
import csv, collections, math, os
H = os.path.dirname(os.path.abspath(__file__))
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v))
FAM = lambda c: {"sinteticas": "synq", "sinteticas-log": "synl", "sinteticas-fun": "synt", "fqf": "fqf", "medium": "ibex", "hard": "ibex", "reales": "ibex"}.get(c, c)
LV = ['h0', 'h14', 'h13', 'h12', 'h11']
d = collections.defaultdict(dict); fam = {}
for r in csv.DictReader(open(os.path.join(H, 'e1/opt.csv'))): d[r['instancia']][r['config']] = r; fam[r['instancia']] = FAM(r['conjunto'])
bad = [(i, c, r['estado']) for i in d for c, r in d[i].items() if r['estado'] != 'SUCCESS']
print('instancias: %d; corridas que no terminan en 120 s: %s' % (len(d), bad))
ids = sorted(i for i in d if all(d[i][a + '_' + l]['estado'] == 'SUCCESS' for a in ('q2kn', 'q2pr') for l in LV))
C = lambda i, a: [max(int(d[i][a + '_' + l]['celdas']), 1) for l in LV]
rows = []
for i in ids:
    k, p = C(i, 'q2kn'), C(i, 'q2pr')
    rows.append(dict(i=i, f=fam[i], k=k, p=p, r0=p[0] / k[0], rm=gm(p) / gm(k), sk=max(k) / min(k), sp=max(p) / min(p),
                     sep='abajo' if max(p) < min(k) else 'arriba' if min(p) > max(k) else 'mezcla'))
n = len(rows)
print('\n== cuanto se mueven las celdas solo con la holgura (max/min de las cinco corridas)')
for a, key in (('q2kn', 'sk'), ('q2pr', 'sp')):
    v = [r[key] for r in rows]
    print('  %s: sin cambio %d de %d; mas de 5 %%: %d; mas de 20 %%: %d; mas de 50 %%: %d; mediana %.3f; maximo %.2f' % (a, sum(x == 1 for x in v), n, sum(x > 1.05 for x in v), sum(x > 1.2 for x in v), sum(x > 1.5 for x in v), sorted(v)[n // 2], max(v)))
print('\n== q2pr / q2kn en celdas')
print('  sin perturbar:               media geometrica %.3f; baja %d, sube %d' % (gm([r['r0'] for r in rows]), sum(r['r0'] < 1 for r in rows), sum(r['r0'] > 1 for r in rows)))
print('  promedio de las 5 holguras:  media geometrica %.3f; baja %d, sube %d' % (gm([r['rm'] for r in rows]), sum(r['rm'] < 1 for r in rows), sum(r['rm'] > 1 for r in rows)))
for f in sorted(set(fam.values())):
    v = [r for r in rows if r['f'] == f]
    if v: print('     %-5s n=%2d  sin perturbar %.3f   promedio %.3f   (baja %d, sube %d)' % (f, len(v), gm([r['r0'] for r in v]), gm([r['rm'] for r in v]), sum(r['rm'] < 1 for r in v), sum(r['rm'] > 1 for r in v)))
sep = collections.Counter(r['sep'] for r in rows)
print('  rangos de las cinco corridas: q2pr siempre por debajo de q2kn en %d; siempre por encima en %d; se mezclan en %d' % (sep['abajo'], sep['arriba'], sep['mezcla']))
ups = [r for r in rows if r['r0'] > 1]
print('\n== las %d que suben sin perturbar: con las cinco holguras quedan siempre por encima %d, se mezclan %d, siempre por debajo %d; su cociente promedio %.3f (sin perturbar %.3f)'
      % (len(ups), sum(r['sep'] == 'arriba' for r in ups), sum(r['sep'] == 'mezcla' for r in ups), sum(r['sep'] == 'abajo' for r in ups), gm([r['rm'] for r in ups]), gm([r['r0'] for r in ups])))
dn = [r for r in rows if r['r0'] < 1]
print('== las %d que bajan sin perturbar: siempre por debajo %d, se mezclan %d, siempre por encima %d; su cociente promedio %.3f (sin perturbar %.3f)'
      % (len(dn), sum(r['sep'] == 'abajo' for r in dn), sum(r['sep'] == 'mezcla' for r in dn), sum(r['sep'] == 'arriba' for r in dn), gm([r['rm'] for r in dn]), gm([r['r0'] for r in dn])))
# prueba de signos sobre las instancias con rangos separados
a, b = sep['abajo'], sep['arriba']
from math import comb
pv = sum(comb(a + b, k) for k in range(0, min(a, b) + 1)) * 2 / 2 ** (a + b) if a + b else float('nan')
print('prueba de signos sobre las %d con rangos separados (%d abajo, %d arriba): p = %.3g' % (a + b, a, b, min(pv, 1.0)))
print('\n== detalle (celdas con holgura 0, 1e-14, 1e-13, 1e-12, 1e-11)')
print('%-32s %-5s %7s %7s  %-6s  %-38s %s' % ('instancia', 'fam', 'r0', 'r prom', 'rangos', 'q2kn', 'q2pr'))
for r in sorted(rows, key=lambda r: -r['r0']):
    print('%-32s %-5s %7.3f %7.3f  %-6s  %-38s %s' % (r['i'], r['f'], r['r0'], r['rm'], r['sep'], ' '.join(map(str, r['k'])), ' '.join(map(str, r['p']))))
