#!/usr/bin/env python3
"""q2sq y q2pr con y sin el simbolo antes del cuadrado (60 s, 221 problemas; 4 instancias largas a 400 s).
uso: python3 analisis.py [csv de 35-q2pr/e1]"""
import csv, collections, math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
def load(p):
    d = collections.defaultdict(dict)
    for r in csv.DictReader(open(p)): d[r['instancia']][r['config']] = r
    return d
FAM = lambda r: {"sinteticas": "synq", "sinteticas-log": "synl", "sinteticas-fun": "synt", "fqf": "fqf", "medium": "ibex", "hard": "ibex", "reales": "ibex"}.get(r["conjunto"], r["conjunto"])
cl = lambda r: max(int(r['celdas']), 1); tm = lambda r: max(float(r['cpu_s']), 1e-4); ok = lambda r: r['estado'] == 'SUCCESS'
d = load(os.path.join(H, 'e1/opt.csv')); C = ['q2kn', 'q2sq_sin', 'q2sq', 'q2pr_sin', 'q2pr']
fam = {i: FAM(d[i]['q2kn']) for i in d}; fams = sorted(set(fam.values()))
print('===== e1: %d problemas, 60 s' % len(d))
for c in C: print('  %-9s resueltas %3d | %s' % (c, sum(ok(d[i][c]) for i in d), '  '.join('%s %d' % (f, sum(ok(d[i][c]) for i in d if fam[i] == f)) for f in fams)))
print('otros estados:', {c: dict(collections.Counter(d[i][c]['estado'] for i in d if not ok(d[i][c]))) for c in C})
inc = []
for i, cs in d.items():
    g = [r for r in cs.values() if ok(r) and r['f_lb'] and r['f_ub']]
    if len(g) > 1:
        lb = max(float(r['f_lb']) for r in g); ub = min(float(r['f_ub']) for r in g)
        if lb > ub + 1e-6 * max(1.0, abs(ub)) + 2e-7: inc.append((i, lb, ub))
print('inconsistencias de optimo:', len(inc), inc[:5])
def cmp(a, b):
    both = [i for i in d if ok(d[i][a]) and ok(d[i][b])]
    ch = sorted((cl(d[i][b]) / cl(d[i][a]), i, d[i][a]['celdas'], d[i][b]['celdas']) for i in both if d[i][a]['celdas'] != d[i][b]['celdas'])
    big = [i for i in both if tm(d[i][a]) >= 1 and tm(d[i][b]) >= 1]
    print('\n%s / %s: ambas %d; celdas %.4f, tiempo %.3f; tiempo por celda (>= 1 s, n=%d) %.3f; cambian las celdas en %d (baja %d, sube %d) %s'
          % (b, a, len(both), gm([cl(d[i][b]) / cl(d[i][a]) for i in both]), gm([tm(d[i][b]) / tm(d[i][a]) for i in both]), len(big),
             gm([(tm(d[i][b]) / cl(d[i][b])) / (tm(d[i][a]) / cl(d[i][a])) for i in big]), len(ch), sum(x[0] < 1 for x in ch), sum(x[0] > 1 for x in ch), dict(collections.Counter(fam[x[1]] for x in ch))))
    for x in ch[:8] + (ch[-8:] if len(ch) > 8 else []): print('    %-32s %9s -> %9s  %.3f' % (x[1], x[2], x[3], x[0]))
    return ch
cmp('q2sq_sin', 'q2sq'); cmp('q2pr_sin', 'q2pr'); cmp('q2kn', 'q2sq'); cmp('q2kn', 'q2pr'); cmp('q2sq', 'q2pr')
if len(sys.argv) > 1:
    z = load(sys.argv[1])
    for a, b in (('q2kn', 'q2kn'), ('q2sq', 'q2sq_sin'), ('q2pr', 'q2pr_sin')):
        both = [i for i in d if i in z and ok(z[i][a]) and ok(d[i][b])]
        dif = [(i, z[i][a]['celdas'], d[i][b]['celdas']) for i in both if z[i][a]['celdas'] != d[i][b]['celdas']]
        print('\n%s de 35-q2pr frente a %s de hoy: %d comunes, celdas distintas en %d; cociente %.4f' % (a, b, len(both), len(dif), gm([cl(d[i][b]) / cl(z[i][a]) for i in both])))
        for x in sorted(dif, key=lambda x: int(x[2]) / max(int(x[1]), 1))[:5]: print('    %-32s %9s -> %9s' % x)
p2 = os.path.join(H, 'e2/opt.csv')
if os.path.exists(p2):
    e = load(p2)
    print('\n===== e2: instancias largas, 400 s (celdas y segundos)')
    print('%-10s' % '' + ''.join('%20s' % c for c in C))
    for i in sorted(e): print('%-10s' % i + ''.join('%20s' % ('%9s %7.1fs' % (e[i][c]['celdas'], float(e[i][c]['cpu_s'] or 0)) if ok(e[i][c]) else e[i][c]['estado']) for c in C))
