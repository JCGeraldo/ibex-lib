#!/usr/bin/env python3
"""Cota que da la fila sola sobre la caja (fobj.cpp): q2kn frente a E, por lado. Para cada fila,
dif_inf = (inf_q2 - inf_E) / grosor_E y dif_sup = (sup_E - sup_q2) / grosor_E; positivo es mejor que E.
Por instancia se toma la mediana de cada lado y la media geometrica del cociente de grosores.
uso: python3 resumen_cotas.py fobj_m0.tsv [fobj_m4.tsv ...]"""
import collections, math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
med = lambda v: sorted(v)[len(v) // 2]
conj = {}
for l in open(os.path.join(H, '..', '42-grosor-filas', 'lista.txt')):
    p = l.strip(); n = os.path.basename(p); d = p.split('/')[-2]
    conj.setdefault(n, {'sinteticas': 'synq', 'sinteticas-log': 'synl', 'sinteticas-fun': 'synt', 'fqf': 'fqf', 'medium': 'ibex', 'hard': 'ibex', 'reales': 'ibex', 'coconut': 'articulo'}.get(d, d))
for f in sys.argv[1:]:
    R = collections.defaultdict(list); seen = set(); cur = None; skip = False
    for l in open(f):
        p = l.rstrip('\n').split('\t')
        if len(p) < 11: continue
        if p[0] != cur: skip = p[0] in seen; seen.add(p[0]); cur = p[0]
        if skip: continue
        v = [float(x) for x in p[3:11]]
        if any(math.isnan(x) or math.isinf(x) for x in v[:6]) or not (v[2] > 1e-9 * max(abs(v[0]), abs(v[1]), 1e-300)) or not v[5] > 0: continue
        t = ((v[3] - v[0]) / v[2], (v[1] - v[4]) / v[2], v[5] / v[2])
        if all(abs(x) < 1e6 for x in t): R[p[0]].append(t)        # fuera las filas de magnitud absurda (desbordes)
    print('== %s: %d instancias con filas no lineales evaluadas por E y por q2kn' % (os.path.basename(f), len(R)))
    print('%-9s %4s | %-28s | %-28s | %-28s' % ('conjunto', 'n', 'grosor: angosta/igual/gruesa', 'cota inf: mejor/igual/peor', 'cota sup: mejor/igual/peor'))
    per = {i: (gm([r[2] for r in v]), med([r[0] for r in v]), med([r[1] for r in v])) for i, v in R.items()}
    for g in ('fqf', 'synq', 'synl', 'synt', 'ibex', 'articulo'):
        ids = [i for i in per if conj.get(i) == g]
        if not ids: continue
        c3 = lambda k, lo, hi, flip=False: '%d / %d / %d' % ((sum(per[i][k] < lo for i in ids), sum(lo <= per[i][k] <= hi for i in ids), sum(per[i][k] > hi for i in ids)) if not flip else (sum(per[i][k] > hi for i in ids), sum(lo <= per[i][k] <= hi for i in ids), sum(per[i][k] < lo for i in ids)))
        print('%-9s %4d | %-28s | %-28s | %-28s' % (g, len(ids), c3(0, 0.95, 1.05), c3(1, -0.01, 0.01, True), c3(2, -0.01, 0.01, True)))
    worst = sorted((min(per[i][1], per[i][2]), i) for i in per if conj.get(i) in ('articulo', 'ibex'))[:15]
    print('reales con peor cota frente a E (mediana del peor lado, en grosores de E): ' + ', '.join('%s %.2f' % (i.replace('.bch', ''), v) for v, i in worst))
