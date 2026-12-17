#!/usr/bin/env python3
"""Compara el grosor de las filas entre configuraciones del cierre experimental (misma semilla, mismas subcajas).
uso: comparar.py base.tsv otra.tsv [otra.tsv ...]"""
import sys, math, collections
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
def load(f):
    d = {}; seen = set(); cur = None; skip = False; k = 0
    for l in open(f):
        p = l.rstrip('\n').split('\t')
        if p[0] == '#': continue
        if p[0] != cur:
            skip = p[0] in seen; seen.add(p[0]); cur = p[0]; k = 0
        if skip: continue
        k += 1
        d[(p[0], p[1], p[2], k)] = ([float(x) for x in p[3:9]], p[9] if len(p) > 9 else '0', float(p[10]) if len(p) > 10 else 0.0)
    return d
B = load(sys.argv[1])
for f in sys.argv[2:]:
    O = load(f); print('==', f, '(filas comunes: %d de %d)' % (len(set(B) & set(O)), len(B)))
    for col, name in ((4, 'q2kn'), (5, 'q2pr')):
        per = collections.defaultdict(list); worse = collections.Counter(); better = collections.Counter(); nrow = 0; vsE = collections.defaultdict(list); vsE0 = collections.defaultdict(list)
        for key in B:
            if key not in O: continue
            b, lin, mag = B[key]; o = O[key][0]
            if lin == '1' or any(math.isnan(x) or math.isinf(x) or not x > 0 for x in b + o) or not (b[2] > 1e-9 * mag): continue
            r = o[col] / b[col]; per[key[0]].append(r); nrow += 1
            vsE[key[0]].append(o[col] / o[2]); vsE0[key[0]].append(b[col] / b[2])
            if r > 1 + 1e-9: worse[key[0]] += 1
            if r < 1 - 1e-9: better[key[0]] += 1
        g = {i: gm(v) for i, v in per.items()}
        ch = sorted((v, i) for i, v in g.items() if abs(v - 1) > 1e-6)
        print(' %s: %d filas en %d instancias; filas mas angostas %d (en %d instancias), mas gruesas %d (en %d instancias)' % (name, nrow, len(g), sum(better.values()), len(better), sum(worse.values()), len(worse)))
        print('   media geometrica del cociente por instancia, entre las que cambian (%d): %.4f; entre todas: %.4f' % (len(ch), gm([v for v, _ in ch]), gm(list(g.values()))))
        print('   mayores mejoras: ' + ', '.join('%s %.3f' % (i.replace('.bch', ''), v) for v, i in ch[:12]))
        print('   mayores perdidas: ' + ', '.join('%s %.3f' % (i.replace('.bch', ''), v) for v, i in ch[::-1][:8] if v > 1))
        e0 = {i: gm(v) for i, v in vsE0.items()}; e1 = {i: gm(v) for i, v in vsE.items()}
        c = lambda e: (sum(1 for v in e.values() if v < 0.95), sum(1 for v in e.values() if 0.95 <= v <= 1.05), sum(1 for v in e.values() if v > 1.05))
        print('   frente a E (angosta/igual/gruesa): base %s -> %s' % (c(e0), c(e1)))
