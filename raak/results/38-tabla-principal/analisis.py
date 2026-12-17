#!/usr/bin/env python3
"""Tabla principal: S+ (splus), SH (sh), E (exact), q2kn y q2pr a 1800 s sobre los 221 problemas.
uso: python3 analisis.py [csv de 29-sh-largo]"""
import csv, collections, math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
def load(p):
    d = collections.defaultdict(dict)
    for r in csv.DictReader(open(p)): d[r['instancia']][r['config']] = r
    return d
FAM = lambda r: {"sinteticas": "synq", "sinteticas-log": "synl", "sinteticas-fun": "synt", "fqf": "fqf", "medium": "ibex", "hard": "ibex", "reales": "ibex"}.get(r["conjunto"], r["conjunto"])
cl = lambda r: max(int(r['celdas']), 1); tm = lambda r: max(float(r['cpu_s']), 1e-4); ok = lambda r: r['estado'] == 'SUCCESS'
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]; ARG1 = ARGS[0] if ARGS else None
C = ['splus', 'sh', 'exact', 'q2kn', 'q2pr']
d = load(os.path.join(H, 'e1/opt.csv')); d = {i: c for i, c in d.items() if all(k in c for k in C)}
# e2: repeticion de synt y synl con la maquina libre (noche del 16 de diciembre); reemplaza a las de e1, que corrieron
# de dia. Con --dia se usa solo e1.
dia = d
if os.path.exists(os.path.join(H, 'e2/opt.csv')) and '--dia' not in sys.argv:
    n2 = load(os.path.join(H, 'e2/opt.csv')); n2 = {i: c for i, c in n2.items() if all(k in c for k in C)}
    d = dict(d); d.update(n2)
    both = [i for i in n2 if i in dia]
    print('e2 reemplaza %d instancias (synt y synl). Mismas celdas de dia y de noche en las resueltas en ambas: %s' % (len(n2),
          {c: '%d de %d' % (sum(dia[i][c]['celdas'] == n2[i][c]['celdas'] for i in both if ok(dia[i][c]) and ok(n2[i][c])), sum(ok(dia[i][c]) and ok(n2[i][c]) for i in both)) for c in C}))
    print('tiempo de noche / de dia (media geometrica, resueltas en ambas con 1 s o mas): %s' % {c: round(gm([tm(n2[i][c]) / tm(dia[i][c]) for i in both if ok(dia[i][c]) and ok(n2[i][c]) and tm(dia[i][c]) >= 1]), 3) for c in C})
    print('cambian de estado: %s' % [(i, c, dia[i][c]['estado'], n2[i][c]['estado']) for i in both for c in C if dia[i][c]['estado'] != n2[i][c]['estado']])
fam = {i: FAM(d[i]['sh']) for i in d}; fams = sorted(set(fam.values()))
print('===== 1800 s, %d instancias completas; por familia: %s' % (len(d), ', '.join('%s %d' % (f, sum(v == f for v in fam.values())) for f in fams)))
for c in C: print('  %-6s resueltas %3d | %s' % (c, sum(ok(d[i][c]) for i in d), '  '.join('%s %d' % (f, sum(ok(d[i][c]) for i in d if fam[i] == f)) for f in fams)))
print('otros estados:', {c: dict(collections.Counter(d[i][c]['estado'] for i in d if not ok(d[i][c]))) for c in C})
print('ERROR:', sorted({i for i in d for c in C if d[i][c]['estado'] == 'ERROR'}), {c: [i for i in d if d[i][c]['estado'] == 'ERROR'] for c in C})
inc = []
for i, cs in d.items():
    g = [r for r in cs.values() if ok(r) and r['f_lb'] and r['f_ub']]
    if len(g) > 1:
        lb = max(float(r['f_lb']) for r in g); ub = min(float(r['f_ub']) for r in g)
        if lb > ub + 1e-6 * max(1.0, abs(ub)) + 2e-7: inc.append((i, lb, ub))
print('inconsistencias de optimo:', len(inc), inc[:5])
print('CPU total (h):', {c: round(sum(float(d[i][c]['cpu_s'] or 0) for i in d) / 3600, 1) for c in C})
print('resueltas dentro de T segundos de CPU:')
for T in (30, 60, 300, 900, 1800): print('   T=%4d  ' % T + '  '.join('%s %d' % (c, sum(ok(d[i][c]) and float(d[i][c]['cpu_s']) <= T for i in d)) for c in C))
unsolved = sorted(i for i in d if not any(ok(d[i][c]) for c in C))
print('ninguna la resuelve (%d): %s' % (len(unsolved), unsolved))
for c in C:
    only = sorted(i for i in d if not ok(d[i][c]) and any(ok(d[i][k]) for k in C))
    print('  no resuelve %-6s (y alguna otra si): %d %s' % (c, len(only), collections.Counter(fam[i] for i in only).most_common()))
def table(ids, tag):
    print('\n--- %s (n=%d): cocientes celdas / tiempo, media geometrica' % (tag, len(ids)))
    for a, b in (('splus', 'sh'), ('sh', 'exact'), ('splus', 'q2kn'), ('sh', 'q2kn'), ('exact', 'q2kn'), ('exact', 'q2pr'), ('q2kn', 'q2pr')):
        line = '  %-12s %.3f/%.3f |' % (b + '/' + a, gm([cl(d[i][b]) / cl(d[i][a]) for i in ids]), gm([tm(d[i][b]) / tm(d[i][a]) for i in ids]))
        for f in fams:
            v = [i for i in ids if fam[i] == f]; line += ' %s(n=%d) %.3f/%.3f' % (f, len(v), gm([cl(d[i][b]) / cl(d[i][a]) for i in v]), gm([tm(d[i][b]) / tm(d[i][a]) for i in v]))
        print(line)
allc = [i for i in d if all(ok(d[i][c]) for c in C)]
table(allc, 'resueltas por las cinco')
table([i for i in allc if max(tm(d[i][c]) for c in C) >= 30], 'resueltas por las cinco y alguna tarda 30 s o mas')
def pair(a, b):
    both = [i for i in d if ok(d[i][a]) and ok(d[i][b])]
    cr = [cl(d[i][b]) / cl(d[i][a]) for i in both]
    big = [i for i in both if tm(d[i][a]) >= 1 and tm(d[i][b]) >= 1]
    print('\n%s / %s sobre las %d que resuelven ambas: celdas %.3f tiempo %.3f; gana (<0,95) %d, empata %d, pierde (>1,05) %d; solo %s %d, solo %s %d; tiempo por celda (>= 1 s, n=%d) %.3f'
          % (b, a, len(both), gm(cr), gm([tm(d[i][b]) / tm(d[i][a]) for i in both]), sum(c < 0.95 for c in cr), sum(0.95 <= c <= 1.05 for c in cr), sum(c > 1.05 for c in cr),
             a, sum(ok(d[i][a]) and not ok(d[i][b]) for i in d), b, sum(ok(d[i][b]) and not ok(d[i][a]) for i in d), len(big), gm([(tm(d[i][b]) / cl(d[i][b])) / (tm(d[i][a]) / cl(d[i][a])) for i in big])))
    for f in fams:
        v = [i for i in both if fam[i] == f]; r = [cl(d[i][b]) / cl(d[i][a]) for i in v]
        print('   %-5s n=%3d celdas %.3f tiempo %.3f (gana %d, pierde %d)' % (f, len(v), gm(r), gm([tm(d[i][b]) / tm(d[i][a]) for i in v]), sum(c < 0.95 for c in r), sum(c > 1.05 for c in r)))
    w = sorted(((cl(d[i][b]) / cl(d[i][a]), i, d[i][a]['celdas'], d[i][b]['celdas']) for i in both), reverse=True)[:8]
    print('   donde mas pierde %s: %s' % (b, [(x[1], x[2], x[3]) for x in w if x[0] > 1.05]))
pair('exact', 'q2kn'); pair('sh', 'q2kn'); pair('splus', 'q2kn'); pair('exact', 'q2pr'); pair('q2kn', 'q2pr'); pair('sh', 'exact'); pair('splus', 'sh')
if ARG1:
    z = load(ARG1)
    for a, b in (('q2kn', 'q2kn'), ('sh', 'sh'), ('af2', 'splus')):
        both = [i for i in d if i in z and a in z[i] and ok(z[i][a]) and ok(d[i][b])]
        dif = [(i, z[i][a]['celdas'], d[i][b]['celdas']) for i in both if z[i][a]['celdas'] != d[i][b]['celdas']]
        print('\n%s de 29-sh-largo frente a %s de hoy: %d comunes, celdas distintas en %d; cociente %.4f; resueltas entonces %d, hoy %d'
              % (a, b, len(both), len(dif), gm([cl(d[i][b]) / cl(z[i][a]) for i in both]), sum(ok(z[i][a]) for i in d if i in z and a in z[i]), sum(ok(d[i][b]) for i in d)))
        if b != 'sh': print('   ', dif[:8])
