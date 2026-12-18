#!/usr/bin/env python3
"""Grosor de las filas con las opciones de productos y funciones contra la base (results/42-grosor-filas/filas.tsv.gz,
que la corrida sin variables reproduce byte a byte). filas_cambios.tsv.gz trae solo las filas que cambian.
uso: python3 comparar_filas.py [filas.tsv.gz de 42] [filas_cambios.tsv.gz]"""
import gzip, sys, os, math, collections
here = os.path.dirname(os.path.abspath(__file__))
fb = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', '42-grosor-filas', 'filas.tsv.gz')
fc = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, 'filas_cambios.tsv.gz')
base = gzip.open(fb, 'rt').read().split('\n')
ch = collections.defaultdict(dict); order = []
for l in gzip.open(fc, 'rt').read().split('\n')[1:]:
    p = l.split('\t')
    if len(p) < 10: continue
    if p[0] not in order: order.append(p[0])
    ch[p[0]][int(p[1]) - 1] = (p[8], p[9])
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
def fl(s):
    try: x = float(s)
    except ValueError: return float('nan')
    return x
rows = []; lin = set(); seen = set(); cur = None; skip = False   # mismas exclusiones que 42-grosor-filas/resumen.py
for k, l in enumerate(base):
    p = l.split('\t')
    if len(p) < 11 or p[0] == '#': continue
    inst, fi = p[0], p[1]; th = [fl(x) for x in p[3:9]]
    if inst != cur:
        skip = inst in seen; seen.add(inst); cur = inst
    if skip: continue
    if p[9] == '1': lin.add((inst, fi))
    if th[2] == th[2] and not (th[2] > 1e-9 * fl(p[10])): continue
    if (inst, fi) in lin or any(not math.isfinite(t) or not (t > 0) for t in th): continue
    rows.append((k, inst[:-4] if inst.endswith('.bch') else inst, p[2], th[2], th[4], th[5]))
TOL = 1e-9
def vsE(val):                                # instancias: mas angosta / igual / mas gruesa que E (media geometrica del cociente, 5 %)
    d = collections.defaultdict(list)
    for (k, i, dep, e, a, b), v in zip(rows, val): d[i].append(v / e)
    g = [gm(v) for v in d.values()]
    return sum(x < 0.95 for x in g), sum(0.95 <= x <= 1.05 for x in g), sum(x > 1.05 for x in g)
print('filas (no lineales, evaluadas por todas las aritmeticas): %d en %d instancias' % (len(rows), len({r[1] for r in rows})))
for c in order:
    print('== %s (filas que cambian: %d)' % (c, len(ch[c])))
    for name, col in (('q2kn', 4), ('q2pr', 5)):
        old = [r[col] for r in rows]; new = []
        for r in rows:
            v = ch[c].get(r[0]); x = fl(v[col - 4]) if v else r[col]
            new.append(x if math.isfinite(x) and x > 0 else r[col])
        per = collections.defaultdict(list)
        for r, o, n in zip(rows, old, new): per[r[1]].append(n / o)
        less = [(r, n / o) for r, o, n in zip(rows, old, new) if n < o * (1 - TOL)]; more = [(r, n / o) for r, o, n in zip(rows, old, new) if n > o * (1 + TOL)]
        chg = {i: gm(v) for i, v in per.items() if any(abs(x - 1) > TOL for x in v)}
        print(' %s: mas angostas %d (en %d instancias), mas gruesas %d (en %d instancias; mayor aumento %.4g)' % (name, len(less), len({r[1] for r, _ in less}), len(more), len({r[1] for r, _ in more}), max([q for _, q in more] or [1])))
        print('   media geometrica del cociente por instancia: entre las %d que cambian %.4f; entre todas %.4f' % (len(chg), gm(list(chg.values())), gm([gm(v) for v in per.values()])))
        s = sorted(chg.items(), key=lambda t: t[1])
        print('   mayores mejoras: ' + ', '.join('%s %.3f' % t for t in s[:12]))
        if s and s[-1][1] > 1 + 1e-6: print('   mayores perdidas: ' + ', '.join('%s %.3f' % t for t in s[::-1][:8] if t[1] > 1 + 1e-6))
        print('   frente a E (angosta / igual / gruesa): %s -> %s' % (vsE(old), vsE(new)))
        for dep in ('0', '5', '10', '20'):
            q = [n / o for r, o, n in zip(rows, old, new) if r[2] == dep]; qq = [x for x in q if abs(x - 1) > TOL]
            print('   profundidad %2s: %5d filas, cambian %4d (%.1f %%), cociente entre las que cambian %.3f' % (dep, len(q), len(qq), 100.0 * len(qq) / max(len(q), 1), gm(qq)))
