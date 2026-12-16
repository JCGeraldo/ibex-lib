#!/usr/bin/env python3
"""Reuso de los bloques de la raiz dentro del solver: q2kn sin (kn) y con (knr) reuso, cada uno con cinco holguras
relativas extra en la fila (0, 1e-14, 1e-13, 1e-12, 1e-11); synq y fqf, 60 s. uso: python3 analisis_solver.py"""
import csv, collections, math, os
H = os.path.dirname(os.path.abspath(__file__))
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
LV = ['h0', 'h14', 'h13', 'h12', 'h11']
d = collections.defaultdict(dict)
for r in csv.DictReader(open(os.path.join(H, 'solver/e1/opt.csv'))): d[r['instancia']][r['config']] = r
fam = lambda i: 'fqf' if i.startswith('fqf') else 'synq'
ok = lambda r: r['estado'] == 'SUCCESS'; cl = lambda r: max(int(r['celdas']), 1); tm = lambda r: max(float(r['cpu_s']), 1e-4)
print('instancias: %d %s' % (len(d), dict(collections.Counter(fam(i) for i in d))))
for a in ('kn', 'knr'): print('  %-3s resueltas por holgura: %s' % (a, [sum(ok(d[i][a + '_' + l]) for i in d) for l in LV]))
full = sorted(i for i in d if all(ok(d[i][a + '_' + l]) for a in ('kn', 'knr') for l in LV))
print('resueltas en las 10 corridas: %d %s' % (len(full), dict(collections.Counter(fam(i) for i in full))))
rows = []
for i in full:
    k = [cl(d[i]['kn_' + l]) for l in LV]; p = [cl(d[i]['knr_' + l]) for l in LV]
    tk = [tm(d[i]['kn_' + l]) for l in LV]; tp = [tm(d[i]['knr_' + l]) for l in LV]
    rows.append(dict(i=i, f=fam(i), k=k, p=p, r0=p[0] / k[0], rm=gm(p) / gm(k), tr=gm(tp) / gm(tk), tsum=sum(tk) / 5,
                     tc=(gm(tp) / gm(p)) / (gm(tk) / gm(k)), sep='abajo' if max(p) < min(k) else 'arriba' if min(p) > max(k) else 'mezcla'))
def rep(v, tag):
    if not v: return
    sep = collections.Counter(r['sep'] for r in v); big = [r for r in v if r['tsum'] >= 1]
    print('%-22s n=%3d  celdas reuso/nuevo: sin perturbar %.3f, promedio de 5 holguras %.3f (sube %d, baja %d, igual %d)  tiempo %.3f | rangos: reuso siempre arriba %d, siempre abajo %d, se mezclan %d | tiempo por celda (>= 1 s, n=%d) %.3f'
          % (tag, len(v), gm([r['r0'] for r in v]), gm([r['rm'] for r in v]), sum(r['rm'] > 1.0001 for r in v), sum(r['rm'] < 0.9999 for r in v), sum(abs(r['rm'] - 1) <= 1e-4 for r in v),
             gm([r['tr'] for r in v]), sep['arriba'], sep['abajo'], sep['mezcla'], len(big), gm([r['tc'] for r in big]) if big else float('nan')))
print()
rep(rows, 'todas'); rep([r for r in rows if r['f'] == 'synq'], 'synq'); rep([r for r in rows if r['f'] == 'fqf'], 'fqf')
for nn in ('n03', 'n05', 'n08', 'n10', 'n20'): rep([r for r in rows if '_' + nn + '_' in r['i']], nn)
rep([r for r in rows if r['tsum'] >= 1], 'las de 1 s o mas')
rep([r for r in rows if r['tsum'] >= 10], 'las de 10 s o mas')
# no resueltas: cota inferior al corte
ns = [i for i in d if all(d[i][a + '_' + l]['estado'] == 'TIME' and d[i][a + '_' + l]['f_lb'] for a in ('kn', 'knr') for l in LV)]
better = sum(sum(float(d[i]['knr_' + l]['f_lb']) for l in LV) > sum(float(d[i]['kn_' + l]['f_lb']) for l in LV) for i in ns)
cells = gm([gm([cl(d[i]['knr_' + l]) for l in LV]) / gm([cl(d[i]['kn_' + l]) for l in LV]) for i in ns]) if ns else float('nan')
print('\nninguna de las 10 corridas termina en 60 s: %d instancias; celdas procesadas reuso/nuevo %.3f; cota inferior media mejor con reuso en %d' % (len(ns), cells, better))
print('\n== las que mas suben y mas bajan (celdas con holgura 0, 1e-14, 1e-13, 1e-12, 1e-11)')
srt = sorted(rows, key=lambda r: -r['rm'])
for r in srt[:10] + srt[-6:]: print('%-34s %6.3f %-6s  nuevo %-34s reuso %s' % (r['i'], r['rm'], r['sep'], ' '.join(map(str, r['k'])), ' '.join(map(str, r['p']))))
