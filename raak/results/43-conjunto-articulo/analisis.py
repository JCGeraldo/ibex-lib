#!/usr/bin/env python3
"""El conjunto del articulo de la multiplicacion exacta (291 de las 298 instancias de su manifiesto) con S+, SH, E,
q2kn y q2pr a 300 s, y los 17 sistemas de ecuaciones a 900 s con las mismas variantes.
uso: python3 analisis.py [RUTA/exact-raf]     (con exact-raf: subconjunto de su tabla 4 y sus resultados a 60 s)"""
import csv, collections, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
def load(p):
    d = collections.defaultdict(dict)
    for r in csv.DictReader(open(p)): d[r['instancia']][r['config']] = r
    return d
cl = lambda r: max(int(r['celdas'] or 0), 1); tm = lambda r: max(float(r['cpu_s'] or 0), 1e-4); ok = lambda r: r['estado'] == 'SUCCESS'
C = ['splus', 'sh', 'exact', 'q2kn', 'q2pr']
d = load(os.path.join(H, 'e1/opt.csv')); d = {i: c for i, c in d.items() if all(k in c for k in C)}
conj = {r['instancia'][:-4]: r['conjunto'] for r in csv.DictReader(open(os.path.join(H, 'manifiesto.csv')))}
sets = ['easy', 'medium', 'hard', 'others', 'blowup', 'unsolved', 'coconutbenchmark-library2']
print('===== conjunto del articulo, 300 s: %d instancias completas' % len(d))
print('%-28s %4s  %s' % ('resueltas', 'n', ' '.join('%6s' % c for c in C)))
for s in sets + ['TODAS']:
    ids = [i for i in d if s == 'TODAS' or conj.get(i) == s]
    print('%-28s %4d  %s' % (s, len(ids), ' '.join('%6d' % sum(ok(d[i][c]) for i in ids) for c in C)))
print('otros estados:', {c: dict(collections.Counter(d[i][c]['estado'] for i in d if not ok(d[i][c]))) for c in C})
q2bad = [i for i in d if 'restricciones_no_soportadas=0' not in (d[i]['q2kn'].get('quad2') or 'restricciones_no_soportadas=0')]
print('instancias con alguna restriccion que q2 no evalua (queda sin fila): %d' % len(q2bad))
inc = []
for i, cs in d.items():
    g = [r for r in cs.values() if ok(r) and r['f_lb'] and r['f_ub']]
    if len(g) > 1:
        lb = max(float(r['f_lb']) for r in g); ub = min(float(r['f_ub']) for r in g)
        if lb > ub + 1e-6 * max(1.0, abs(ub)) + 2e-7: inc.append((i, lb, ub))
print('inconsistencias de optimo:', len(inc), inc[:8])
print('CPU total (h):', {c: round(sum(float(d[i][c]['cpu_s'] or 0) for i in d) / 3600, 1) for c in C})
print('resueltas dentro de T segundos:')
for T in (10, 60, 300): print('   T=%3d  ' % T + '  '.join('%s %d' % (c, sum(ok(d[i][c]) and float(d[i][c]['cpu_s']) <= T for i in d)) for c in C))
def tabla(ids, tag):
    allc = [i for i in ids if all(ok(d[i][c]) for c in C)]
    print('\n--- %s: %d instancias, %d resueltas por las cinco. Cocientes celdas / tiempo (media geometrica)' % (tag, len(ids), len(allc)))
    for a, b in (('splus', 'sh'), ('sh', 'exact'), ('splus', 'q2kn'), ('exact', 'q2kn'), ('exact', 'q2pr'), ('q2kn', 'q2pr')):
        cr = [cl(d[i][b]) / cl(d[i][a]) for i in allc]
        print('  %-12s %.3f / %.3f   celdas: gana (<0,95) %3d, empata %3d, pierde (>1,05) %3d   | >= 1 s (n=%d): %.3f / %.3f' % (b + '/' + a, gm(cr), gm([tm(d[i][b]) / tm(d[i][a]) for i in allc]),
              sum(c < 0.95 for c in cr), sum(0.95 <= c <= 1.05 for c in cr), sum(c > 1.05 for c in cr),
              sum(max(tm(d[i][a]), tm(d[i][b])) >= 1 for i in allc), gm([cl(d[i][b]) / cl(d[i][a]) for i in allc if max(tm(d[i][a]), tm(d[i][b])) >= 1]), gm([tm(d[i][b]) / tm(d[i][a]) for i in allc if max(tm(d[i][a]), tm(d[i][b])) >= 1])))
    return allc
allc = tabla(list(d), 'todas')
for s in sets: tabla([i for i in d if conj.get(i) == s], s)
print('\n== solo una de las dos resuelve (exact frente a q2kn):')
print('   solo q2kn:', sorted(i for i in d if ok(d[i]['q2kn']) and not ok(d[i]['exact'])))
print('   solo exact:', sorted(i for i in d if ok(d[i]['exact']) and not ok(d[i]['q2kn'])))
print('   solo q2pr (y no q2kn):', sorted(i for i in d if ok(d[i]['q2pr']) and not ok(d[i]['q2kn'])), '| solo q2kn (y no q2pr):', sorted(i for i in d if ok(d[i]['q2kn']) and not ok(d[i]['q2pr'])))
w = sorted(((cl(d[i]['q2kn']) / cl(d[i]['exact']), i, d[i]['exact']['celdas'], d[i]['q2kn']['celdas'], d[i]['q2pr']['celdas']) for i in allc if max(tm(d[i]['exact']), tm(d[i]['q2kn'])) >= 0.5))
print('\n== q2kn / exact, instancias de 0,5 s o mas: las 12 mejores y las 12 peores (celdas exact, q2kn, q2pr)')
for x in w[:12] + w[-12:]: print('   %-22s %-10s %9s %9s %9s  %.3f' % (x[1], conj.get(x[1], '')[:10], x[2], x[3], x[4], x[0]))
none = [i for i in d if all(d[i][c]['estado'] == 'TIME' and d[i][c]['f_lb'] for c in C)]
best = collections.Counter()
for i in none:
    lb = {c: float(d[i][c]['f_lb']) for c in C}; m = max(lb.values())
    if all(abs(v - m) <= 1e-7 * max(1, abs(m)) for v in lb.values()): best['todas igual'] += 1; continue
    for c in C:
        if lb[c] >= m - 1e-7 * max(1, abs(m)): best[c] += 1
print('\nninguna termina en 300 s: %d; veces con la mejor cota inferior al corte: %s' % (len(none), dict(best)))
if len(sys.argv) > 1:
    RAF = sys.argv[1]
    sd = {}
    for f in os.listdir(os.path.join(RAF, 'ibex/results/sdiag')):
        kv = dict(re.findall(r'(\w+)=(\d+)', open(os.path.join(RAF, 'ibex/results/sdiag', f)).read())); sd[f[:-4]] = {k: int(v) for k, v in kv.items()}
    s110 = [i for i in d if sd.get(i, {}).get('s_mas_ancho', 0) > 0]
    s43 = [i for i in d if sd.get(i, {}).get('productos', 0) > 0 and sd[i].get('s_mas_ancho_10', 0) >= 0.1 * sd[i]['productos']]
    tabla(s110, 'las de su tabla 4 (S encierra algun producto mas ancho que E)')
    tabla(s43, 'S mas de 10 % mas ancho en al menos 10 % de los productos')
    T = collections.defaultdict(dict)
    for row in csv.reader(open(os.path.join(RAF, 'ibex/results/table5_interleaved_all.csv'))):
        if row and '/' in row[0]: T[row[0].split('/', 1)[1]][row[1].split('_')[1]] = row
    b = [i for i in d if i in T and 'exact' in T[i] and T[i]['exact'][2] == 'SUCCESS' and ok(d[i]['exact']) and float(d[i]['exact']['cpu_s']) <= 60]
    dif = [i for i in b if T[i]['exact'][3] != d[i]['exact']['celdas']]
    print('\nexact: resueltas aqui en 60 s y en su tabla (60 s, CLP): %d comunes; mismas celdas en %d; cociente de celdas (nuestro/suyo) %.3f' % (len(b), len(b) - len(dif), gm([cl(d[i]['exact']) / max(int(T[i]['exact'][3]), 1) for i in b])))
    print('resueltas en 60 s: suyas (exact) %d de %d; nuestras %d' % (sum(T[i].get('exact', [0, 0, ''])[2] == 'SUCCESS' for i in d if i in T), sum(i in T for i in d), sum(ok(d[i]['exact']) and float(d[i]['exact']['cpu_s']) <= 60 for i in d)))
# ---------------- sistemas
p2 = os.path.join(H, 'e2/csp.csv')
if os.path.exists(p2):
    e = collections.defaultdict(dict)
    for r in csv.DictReader(open(p2)): e[r['instancia']][r['config']] = r
    e = {i: c for i, c in e.items() if all(k in c for k in C)}
    print('\n===== 17 sistemas de ecuaciones, 900 s: %d completos' % len(e))
    print('%-16s' % '' + ''.join('%22s' % c for c in C))
    for i in sorted(e): print('%-16s' % i + ''.join('%22s' % ('%s %s c %ss' % (e[i][c]['estado'][:7], e[i][c]['celdas'], (e[i][c]['tiempo'] or '')[:6])) for c in C))
    fin = lambda r: r['estado'] not in ('TIMEOUT', 'TIME', 'ERROR', None, '') and 'TIME' not in (r['estado'] or '')
    print('terminan: ', {c: sum(fin(e[i][c]) for i in e) for c in C}, '| estados:', {c: dict(collections.Counter(e[i][c]['estado'] for i in e)) for c in C})
    allc = [i for i in e if all(fin(e[i][c]) for c in C)]
    print('terminan con las cinco: %d. Cocientes celdas / tiempo:' % len(allc))
    for a, b in (('splus', 'sh'), ('sh', 'exact'), ('exact', 'q2kn'), ('exact', 'q2pr'), ('q2kn', 'q2pr')):
        print('  %-12s %.3f / %.3f' % (b + '/' + a, gm([max(int(e[i][b]['celdas'] or 1), 1) / max(int(e[i][a]['celdas'] or 1), 1) for i in allc]), gm([max(float(e[i][b]['tiempo'] or 0), 1e-3) / max(float(e[i][a]['tiempo'] or 0), 1e-3) for i in allc])))
    print('soluciones encontradas (solution/boundary/unknown):')
    for i in sorted(e): print('  %-16s %s' % (i, '  '.join('%s %s/%s/%s' % (c, e[i][c].get('solution', ''), e[i][c].get('boundary', ''), e[i][c].get('unknown', '')) for c in C)))
