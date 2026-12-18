#!/usr/bin/env python3
"""Resume runs.txt: celdas minimas, mediana y maximas de cada instancia y configuracion sobre las cinco holguras, y si los
rangos de dos configuraciones se separan."""
import collections, os, sys
f = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'runs.txt')
d = collections.defaultdict(dict); order = []
for l in open(f):
    p = l.split()
    if len(p) != 5: continue
    if p[0] not in order: order.append(p[0])
    d[p[0]].setdefault(p[1], []).append(int(p[4]) if p[3] == 'OK' else None)
print('%-18s %-22s %-22s %-22s  %s' % ('instancia', 'base', 'lin', 'linflat', 'lectura (lin; linflat)'))
for i in order:
    s = {}
    for c in ('base', 'lin', 'linflat'):
        v = sorted(x for x in d[i].get(c, []) if x is not None); s[c] = v
    fmt = lambda v: '%d / %d / %d' % (v[0], v[len(v) // 2], v[-1]) if v else '-'
    def lect(c):
        a, b = s['base'], s[c]
        if not a or not b: return '?'
        if b[-1] < a[0]: return 'menos (rangos separados, mediana %.3f)' % (b[len(b) // 2] / a[len(a) // 2])
        if b[0] > a[-1]: return 'mas (rangos separados, mediana %.3f)' % (b[len(b) // 2] / a[len(a) // 2])
        return 'se solapan (mediana %.3f)' % (b[len(b) // 2] / a[len(a) // 2])
    print('%-18s %-22s %-22s %-22s  %s; %s' % (i, fmt(s['base']), fmt(s['lin']), fmt(s['linflat']), lect('lin'), lect('linflat')))
