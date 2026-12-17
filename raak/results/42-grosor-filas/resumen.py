#!/usr/bin/env python3
"""Resume filas.tsv: grosor de la fila de q2, q2kn y q2pr dividido por el de E (y el de S y SH), por instancia y por
conjunto, en la caja inicial y en subcajas. Se dejan fuera las filas en que el grosor es solo redondeo (funciones lineales, o
grosor de E menor que 1e-9 veces la magnitud de la funcion en la caja) y aquellas en que alguna evaluacion falla."""
import csv, collections, math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
conj = {}
for l in open(os.path.join(H, 'lista.txt')):
    p = l.strip(); n = os.path.basename(p)
    d = p.split('/')[-2]
    conj.setdefault(n, {'sinteticas': 'synq', 'sinteticas-log': 'synl', 'sinteticas-fun': 'synt', 'fqf': 'fqf', 'medium': 'ibex', 'hard': 'ibex', 'reales': 'ibex', 'coconut': 'articulo'}.get(d, d))
man = os.path.expanduser('~/ibex-local/results/noche-20261216/manifiesto.csv')
orig = {r['instancia']: r['conjunto'] for r in csv.DictReader(open(man))} if os.path.exists(man) else {}
R = collections.defaultdict(list); lin = set(); seen = set(); cur = None
for l in __import__('gzip').open(os.path.join(H, 'filas.tsv.gz'), 'rt'):
    p = l.rstrip('\n').split('\t')
    if p[0] == '#': continue
    inst, fi, D = p[0], int(p[1]), int(p[2]); th = [float(x) for x in p[3:9]]
    if inst != cur:                       # una instancia repetida en la lista (las de Ibex estan en los dos conjuntos)
        if inst in seen: skip = True
        else: skip = False; seen.add(inst)
        cur = inst
    if skip: continue
    if len(p) > 9 and p[9] == '1': lin.add((inst, fi))
    if len(p) > 10 and th[2] == th[2] and not (th[2] > 1e-9 * float(p[10])): continue
    if (inst, fi) in lin or any(math.isnan(t) or not (t > 0) or math.isinf(t) for t in th): continue
    R[inst].append((fi, D, th))
N = ['S', 'SH', 'E', 'q2', 'q2kn', 'q2pr']
print('instancias con al menos una fila no lineal evaluada por todas: %d (de %d en filas.tsv); funciones lineales omitidas: %d' % (len(R), len(seen), len(lin)))
def ratios(rows, k, ref=2): return [t[k] / t[ref] for _, _, t in rows]
per = {i: {N[k]: gm(ratios(rows, k)) for k in range(6)} for i, rows in R.items()}
def grupo(i): return conj.get(i, '?')
print('\n== grosor / grosor de E, media geometrica por instancia y luego entre instancias')
print('%-10s %4s  %s' % ('conjunto', 'n', ' '.join('%7s' % x for x in ('S', 'SH', 'q2', 'q2kn', 'q2pr'))))
for g in ['fqf', 'synq', 'synl', 'synt', 'ibex', 'articulo', 'TODAS']:
    ids = [i for i in per if g == 'TODAS' or grupo(i) == g]
    if ids: print('%-10s %4d  %s   | mediana: %s' % (g, len(ids), ' '.join('%7.3f' % gm([per[i][x] for i in ids]) for x in ('S', 'SH', 'q2', 'q2kn', 'q2pr')),
                                              ' '.join('%7.3f' % sorted(per[i][x] for i in ids)[len(ids) // 2] for x in ('S', 'SH', 'q2', 'q2kn', 'q2pr'))))
print('\n== lo mismo por profundidad (todas las instancias)')
for D in (0, 5, 10, 20):
    v = {x: [] for x in N}
    for i, rows in R.items():
        rr = [r for r in rows if r[1] == D]
        if rr:
            for k in range(6): v[N[k]].append(gm(ratios(rr, k)))
    print('  %2d bisecciones  n=%3d  %s' % (D, len(v['E']), ' '.join('%s %.3f' % (x, gm(v[x])) for x in ('S', 'SH', 'q2', 'q2kn', 'q2pr'))))
print('\n== instancias segun q2kn / E y q2pr / E (media geometrica de sus filas)')
for x in ('q2kn', 'q2pr'):
    for g in ['fqf', 'synq', 'synl', 'synt', 'ibex', 'articulo']:
        ids = [i for i in per if grupo(i) == g]
        if ids: print('  %-5s %-9s n=%3d  mas angosta que E (<0,95): %3d   igual: %3d   mas gruesa (>1,05): %3d' % (x, g, len(ids), sum(per[i][x] < 0.95 for i in ids), sum(0.95 <= per[i][x] <= 1.05 for i in ids), sum(per[i][x] > 1.05 for i in ids)))
print('\n== reales (ibex y articulo) donde q2kn queda mas gruesa que E en mas de 5 %: q2kn/E, q2pr/E, SH/E')
bad = sorted(((per[i]['q2kn'], i) for i in per if grupo(i) in ('ibex', 'articulo') and per[i]['q2kn'] > 1.05), reverse=True)
for r, i in bad: print('  %-22s %-9s %7.3f %7.3f %7.3f' % (i[:-4], orig.get(i, grupo(i)), r, per[i]['q2pr'], per[i]['SH']))
print('\n== reales donde q2kn queda mas angosta que E en mas de 20 %')
good = sorted((per[i]['q2kn'], i) for i in per if grupo(i) in ('ibex', 'articulo') and per[i]['q2kn'] < 0.8)
for r, i in good: print('  %-22s %-9s %7.3f %7.3f %7.3f' % (i[:-4], orig.get(i, grupo(i)), r, per[i]['q2pr'], per[i]['SH']))
