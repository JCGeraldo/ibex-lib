#!/usr/bin/env python3
"""Pendiente de la linealizacion de funciones en q2kn (Q2_SLOPE): celdas con pendiente 1 (derivada en el punto medio) y
2 (promedio con la secante) frente a la secante (0, las celdas de q2kn de los barridos, mismo comportamiento) y frente a E.
Solo celdas: estas corridas fueron con prioridad baja y sus tiempos no son comparables.
uso: python3 analisis.py r2.txt"""
import csv, collections, math, os, sys
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
base = {}; conj = {}
def load(p, sets=None):
    for r in csv.DictReader(open(os.path.expanduser(p))):
        if sets and r['conjunto'] not in sets: continue
        if r['config'] in ('q2kn', 'exact') and (r['instancia'], r['config']) not in base:
            base[(r['instancia'], r['config'])] = (r['estado'], max(int(r['celdas'] or 0), 1)); conj[r['instancia']] = r['conjunto']
R38 = '~/ibex-local/ibex-lib/raak/results/38-tabla-principal/'
load(R38 + 'e2/opt.csv', ('sinteticas-fun', 'sinteticas-log')); load(R38 + 'e1/opt.csv', ('sinteticas-fun', 'sinteticas-log'))
load('~/ibex-local/ibex-lib/raak/results/43-conjunto-articulo/e1/opt.csv')
new = collections.defaultdict(dict)
for l in open(sys.argv[1]):
    p = l.split()
    if len(p) >= 6 and p[4] == 'OK': new[p[0]][p[2]] = max(int(p[5]), 1)
    elif len(p) >= 5 and p[4] in ('TIME', 'ERR'): new[p[0]][p[2]] = None
def grupo(i): c = conj.get(i, '?'); return {'sinteticas-fun': 'synt', 'sinteticas-log': 'synl'}.get(c, 'articulo')
ids = [i for i in new if '1' in new[i] and '2' in new[i] and base.get((i, 'q2kn'), ('', 0))[0] == 'SUCCESS']
print('instancias: %d (resueltas por q2kn con la secante en menos de 60 s)' % len(ids))
print('no terminan en 120 s: pendiente 1: %s; pendiente 2: %s' % ([i for i in ids if new[i]['1'] is None], [i for i in ids if new[i]['2'] is None]))
for g in ('articulo', 'synt', 'synl', 'TODAS'):
    G = [i for i in ids if (g == 'TODAS' or grupo(i) == g) and new[i]['1'] and new[i]['2']]
    if not G: continue
    print('\n== %s: %d instancias' % (g, len(G)))
    for s, name in (('1', 'punto medio'), ('2', 'promedio')):
        q = [new[i][s] / base[(i, 'q2kn')][1] for i in G]
        ch = [x for x in q if abs(x - 1) > 1e-9]
        print('  pendiente %s (%s) / secante: celdas %.3f | cambian %d: gana (<0,95) %d, pierde (>1,05) %d; media entre las que cambian %.3f' % (s, name, gm(q), len(ch), sum(x < 0.95 for x in q), sum(x > 1.05 for x in q), gm(ch)))
    GE = [i for i in G if base.get((i, 'exact'), ('', 0))[0] == 'SUCCESS']
    for s, name in (('0', 'secante'), ('1', 'punto medio'), ('2', 'promedio')):
        q = [(base[(i, 'q2kn')][1] if s == '0' else new[i][s]) / base[(i, 'exact')][1] for i in GE]
        print('  q2kn con %-11s / E (%d comunes): celdas %.3f | gana %d, empata %d, pierde %d' % (name, len(GE), gm(q), sum(x < 0.95 for x in q), sum(0.95 <= x <= 1.05 for x in q), sum(x > 1.05 for x in q)))
G = [i for i in ids if new[i]['1'] and new[i]['2']]
print('\nmayores cambios con la pendiente 1 (instancia, conjunto, E, secante, punto medio, promedio):')
key = lambda i: new[i]['1'] / base[(i, 'q2kn')][1]
for i in sorted(G, key=key)[:15] + sorted(G, key=key)[-12:]:
    print('  %-26s %-9s %9s %9d %9d %9d   %.3f' % (i, grupo(i), base.get((i, 'exact'), ('', '-'))[1], base[(i, 'q2kn')][1], new[i]['1'], new[i]['2'], key(i)))
