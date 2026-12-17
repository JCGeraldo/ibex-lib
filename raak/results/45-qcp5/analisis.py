#!/usr/bin/env python3
"""Resumen de un barrido de barrido_lr.py / barrido_cfg.py: resueltas por configuracion y por conjunto, cocientes de
celdas y tiempo (media geometrica) sobre las resueltas por todas y de cada configuracion contra la de referencia sobre
las que resuelven ambas, inconsistencias de optimo y, con --detalle, la tabla por instancia.
uso: python3 analisis_cfg.py opt.csv [config de referencia] [--detalle]"""
import csv, collections, math, sys
args = [a for a in sys.argv[1:] if not a.startswith('--')]; det = '--detalle' in sys.argv
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
d = collections.defaultdict(dict); C = []; conj = {}
for r in csv.DictReader(open(args[0])):
    d[r['instancia']][r['config']] = r; conj[r['instancia']] = r.get('conjunto', '')
    if r['config'] not in C: C.append(r['config'])
ref = args[1] if len(args) > 1 else C[0]
comp = {i: c for i, c in d.items() if all(k in c for k in C)}
ok = lambda r: r['estado'] == 'SUCCESS'; cl = lambda r: max(int(r['celdas'] or 0), 1); tm = lambda r: max(float(r['cpu_s'] or 0), 1e-4)
print('instancias completas: %d (de %d con alguna corrida); configuraciones: %s; referencia: %s' % (len(comp), len(d), ' '.join(C), ref))
sets = sorted(set(conj[i] for i in comp))
print('\n%-28s %4s  %s' % ('resueltas', 'n', ' '.join('%11s' % c for c in C)))
for s in sets + (['TODAS'] if len(sets) > 1 else []):
    ids = [i for i in comp if s == 'TODAS' or conj[i] == s]
    print('%-28s %4d  %s' % (s or '-', len(ids), ' '.join('%11d' % sum(ok(comp[i][c]) for i in ids) for c in C)))
print('otros estados:', {c: dict(collections.Counter(comp[i][c]['estado'] for i in comp if not ok(comp[i][c]))) for c in C})
print('horas de CPU:', ' '.join('%s %.2f' % (c, sum(tm(comp[i][c]) for i in comp) / 3600) for c in C))
allok = [i for i in comp if all(ok(comp[i][c]) for c in C)]
print('\nsobre las %d resueltas por todas (celdas / tiempo, media geometrica, contra %s):' % (len(allok), ref))
for c in C:
    if c != ref: print('  %-12s %.3f / %.3f' % (c, gm([cl(comp[i][c]) / cl(comp[i][ref]) for i in allok]), gm([tm(comp[i][c]) / tm(comp[i][ref]) for i in allok])))
print('\ncada una contra %s, sobre las que resuelven ambas (n; celdas / tiempo; gana / empata / pierde en celdas, 5 %%):' % ref)
for c in C:
    if c == ref: continue
    ids = [i for i in comp if ok(comp[i][c]) and ok(comp[i][ref])]
    q = [cl(comp[i][c]) / cl(comp[i][ref]) for i in ids]
    print('  %-12s %4d  %.3f / %.3f   %d / %d / %d   solo %s: %d, solo %s: %d' % (c, len(ids), gm(q), gm([tm(comp[i][c]) / tm(comp[i][ref]) for i in ids]),
          sum(x < 0.95 for x in q), sum(0.95 <= x <= 1.05 for x in q), sum(x > 1.05 for x in q), c, sum(ok(comp[i][c]) and not ok(comp[i][ref]) for i in comp), ref, sum(ok(comp[i][ref]) and not ok(comp[i][c]) for i in comp)))
inc = []
for i in comp:
    v = [(c, float(comp[i][c]['f_ub'])) for c in C if ok(comp[i][c]) and comp[i][c]['f_ub'] not in ('', 'inf', 'nan')]
    if len(v) > 1:
        lo = min(x for _, x in v); hi = max(x for _, x in v)
        if hi - lo > 2e-6 * max(1.0, abs(lo), abs(hi)) + 2e-6: inc.append((i, v))
print('\ninconsistencias de optimo (mas de 2e-6 relativo o absoluto entre resueltas): %d' % len(inc))
for i, v in inc[:20]: print('  ', i, ' '.join('%s=%.9g' % x for x in v))
if det:
    print('\n%-34s %s' % ('instancia', ' '.join('%22s' % c for c in C)))
    for i in sorted(comp):
        print('%-34s %s' % (i[:34], ' '.join('%22s' % ('%s %d %.1fs' % ('ok' if ok(comp[i][c]) else comp[i][c]['estado'][:5], cl(comp[i][c]), tm(comp[i][c]))) for c in C)))
