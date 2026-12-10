#!/usr/bin/env python3
"""Lineas base del articulo de la multiplicacion exacta (S+ = splus, SH = sh, E = exact) frente a los cierres de q2.
uso: python3 analisis.py [csv de 29-sh-largo] [csv de 33-q2sq] [table5_interleaved.csv de exact-raf]"""
import csv, collections, math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
def load(p):
    d = collections.defaultdict(dict)
    for r in csv.DictReader(open(p)): d[r['instancia']][r['config']] = r
    return d
FAM = lambda r: {"sinteticas": "synq", "sinteticas-log": "synl", "sinteticas-fun": "synt", "fqf": "fqf", "medium": "ibex", "hard": "ibex", "reales": "ibex"}.get(r["conjunto"], r["conjunto"])
cl = lambda r: max(int(r['celdas']), 1)
tm = lambda r: max(float(r['cpu_s']), 1e-4)
ok = lambda r: r['estado'] == 'SUCCESS'

# ---------------- e1: synp
d = load(os.path.join(H, 'e1/opt.csv')); C = ['af2', 'splus', 'sh', 'exact', 'q2', 'q2kn', 'q2sq', 'q2pc']
T = collections.defaultdict(dict)
if len(sys.argv) > 3:
    for row in csv.reader(open(sys.argv[3])):
        if row and row[0].startswith('synp/'): T[row[0].split('/', 1)[1]][row[1].split('_')[1]] = row[3]
print('===== e1: synp, 60 s (%d instancias; todas resueltas por todas: %s)' % (len(d), all(ok(d[i][c]) for i in d for c in C)))
print('%-14s' % 'celdas' + ''.join('%8s' % c for c in C) + '   | articulo: af2 splus sh exact')
for i in sorted(d): print('%-14s' % i + ''.join('%8s' % d[i][c]['celdas'] for c in C) + '   | ' + ' '.join(T[i].get(v, '?') for v in ('af2', 'splus', 'sh', 'exact')))
print('media geometrica de celdas / splus:', {c: round(gm([cl(d[i][c]) / cl(d[i]['splus']) for i in d]), 3) for c in C})

# ---------------- e2: candidatas
d = load(os.path.join(H, 'e2/opt.csv')); C = ['splus', 'sh', 'exact', 'q2kn', 'q2sq', 'q2pc']
print('\n===== e2: %d instancias reales con productos compuestos que no estaban en el conjunto, 300 s' % len(d))
print('resueltas:', {c: sum(ok(d[i][c]) for i in d) for c in C})
print('otros estados:', {c: dict(collections.Counter(d[i][c]['estado'] for i in d if not ok(d[i][c]))) for c in C})
print('%-12s' % '' + ''.join('%20s' % c for c in C))
for i in sorted(d):
    def cell(c):
        r = d[i][c]
        if ok(r): return '%9s %6.1fs' % (r['celdas'], float(r['cpu_s']))
        return '%s lb=%.6g' % (r['estado'][:4], float(r['f_lb'])) if r['f_lb'] else r['estado']
    print('%-12s' % i + ''.join('%20s' % cell(c) for c in C))
allc = [i for i in d if all(ok(d[i][c]) for c in C)]
print('resueltas por todas: %d; celdas / splus: %s' % (len(allc), {c: round(gm([cl(d[i][c]) / cl(d[i]['splus']) for i in allc]), 3) for c in C}))
none = [i for i in d if all(d[i][c]['estado'] == 'TIME' and d[i][c]['f_lb'] for c in C)]
best = collections.Counter()
for i in none:
    lb = {c: float(d[i][c]['f_lb']) for c in C}; m = max(lb.values())
    for c in C:
        if lb[c] >= m - 1e-9 * max(1, abs(m)): best[c] += 1
print('ninguna termina: %d; veces con la mejor cota inferior: %s' % (len(none), dict(best)))

# ---------------- e3: los 221 problemas
d = load(os.path.join(H, 'e3/opt.csv')); C = ['splus', 'sh', 'exact', 'q2kn']
fam = {i: FAM(d[i]['sh']) for i in d}; fams = sorted(set(fam.values()))
print('\n===== e3: %d problemas, 60 s' % len(d))
for c in C: print('  %-6s resueltas %3d | %s' % (c, sum(ok(d[i][c]) for i in d), '  '.join('%s %d' % (f, sum(ok(d[i][c]) for i in d if fam[i] == f)) for f in fams)))
print('otros estados:', {c: dict(collections.Counter(d[i][c]['estado'] for i in d if not ok(d[i][c]))) for c in C})
print('ERROR:', [(i, c) for i in d for c in C if d[i][c]['estado'] == 'ERROR'])
print('CPU h:', {c: round(sum(float(d[i][c]['cpu_s'] or 0) for i in d) / 3600, 2) for c in C})
allc = [i for i in d if all(ok(d[i][c]) for c in C)]
print('resueltas por las cuatro: %d. cocientes celdas/tiempo (media geometrica):' % len(allc))
for a, b in (('splus', 'sh'), ('splus', 'exact'), ('sh', 'exact'), ('splus', 'q2kn'), ('sh', 'q2kn'), ('exact', 'q2kn')):
    line = '  %-12s %.3f/%.3f |' % (b + '/' + a, gm([cl(d[i][b]) / cl(d[i][a]) for i in allc]), gm([tm(d[i][b]) / tm(d[i][a]) for i in allc]))
    for f in fams:
        ids = [i for i in allc if fam[i] == f]; line += ' %s(n=%d) %.3f/%.3f' % (f, len(ids), gm([cl(d[i][b]) / cl(d[i][a]) for i in ids]), gm([tm(d[i][b]) / tm(d[i][a]) for i in ids]))
    print(line)
both = [i for i in d if ok(d[i]['sh']) and ok(d[i]['exact'])]
print('E / SH sobre las %d que resuelven ambas:' % len(both))
for f in fams + ['TODAS']:
    v = [cl(d[i]['exact']) / cl(d[i]['sh']) for i in both if f == 'TODAS' or fam[i] == f]
    print('   %-6s n=%3d celdas %.3f; E menos (<0,99) %d, mas (>1,01) %d' % (f, len(v), gm(v), sum(c < 0.99 for c in v), sum(c > 1.01 for c in v)))
if len(sys.argv) > 1:
    z = load(sys.argv[1])
    b = [i for i in d if ok(d[i]['splus']) and ok(z[i]['af2'])]
    dif = [(i, z[i]['af2']['celdas'], d[i]['splus']['celdas']) for i in b if z[i]['af2']['celdas'] != d[i]['splus']['celdas']]
    print('\nsplus frente a af2 de 29-sh-largo: %d comunes, celdas distintas en %d %s' % (len(b), len(dif), dif))
    b = [i for i in d if ok(d[i]['sh']) and ok(z[i]['sh'])]
    r = sorted((cl(d[i]['sh']) / cl(z[i]['sh']), i, z[i]['sh']['celdas'], d[i]['sh']['celdas']) for i in b if d[i]['sh']['celdas'] != z[i]['sh']['celdas'])
    print('sh (con el parche 0019) frente a sh de 29-sh-largo: %d comunes, celdas distintas en %d; media geometrica del cociente %.4f sobre todas, %.4f sobre las distintas'
          % (len(b), len(r), gm([cl(d[i]['sh']) / cl(z[i]['sh']) for i in b]), gm([x[0] for x in r])))
    print('   por familia:', dict(collections.Counter(fam[x[1]] for x in r)), '| cambian mas de 5 %%: %d, mas de 20 %%: %d' % (sum(abs(math.log(x[0])) > 0.05 for x in r), sum(abs(math.log(x[0])) > 0.2 for x in r)))
    for x in r[:6] + r[-6:]: print('   %-30s %8s -> %8s  %.3f' % (x[1], x[2], x[3], x[0]))
    b = [i for i in d if ok(d[i]['q2kn']) and ok(z[i]['q2kn'])]
    print('q2kn frente a 29-sh-largo: %d comunes, celdas distintas en %d' % (len(b), sum(d[i]['q2kn']['celdas'] != z[i]['q2kn']['celdas'] for i in b)))
