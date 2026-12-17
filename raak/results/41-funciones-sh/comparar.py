#!/usr/bin/env python3
"""Las nueve funciones de prueba de Skalna y Hladik (2017, tabla 3), con las cajas del articulo «Exact multiplication of
reduced affine forms»: sobrestimacion del rango, (1 - ancho verdadero / ancho de la cota) * 100, con los cierres de q2
y con S, SH y E (tomadas de results/sh_benchmark.json de rilianx/exact-raf, potencias como productos repetidos).
uso: python3 comparar.py RUTA/exact-raf RUTA/q2rango"""
import json, os, re, subprocess, sys
RAF, BIN = sys.argv[1], sys.argv[2]
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RAF, 'experiments'))
src = open(os.path.join(RAF, 'experiments', 'sh_benchmark.py')).read()
FUNCTIONS = eval(src[src.index('FUNCTIONS = [') + len('FUNCTIONS = '):src.index(']\n\n\ndef evaluate') + 1])
ref = {r['function']: r for r in json.load(open(os.path.join(RAF, 'results', 'sh_benchmark.json')))}
def prod(expr):                      # x^k -> x*x*...*x ; (..)^2 -> (..)*(..) no se toca: el evaluador ya lo trata como producto
    return re.sub(r'(x\d+)\^(\d+)', lambda m: '(' + '*'.join([m.group(1)] * int(m.group(2))) + ')', expr)
os.makedirs(os.path.join(H, 'bch'), exist_ok=True)
C = ['q2', 'q2kn', 'q2pc', 'q2full', 'q2sq', 'q2pr']
print('%-20s %24s | %6s %6s %6s | %s' % ('funcion', 'rango verdadero', 'S', 'SH', 'E', ' '.join('%7s' % c for c in C)))
rows = []
for name, n, (a, b), expr in FUNCTIONS:
    out = {}
    for tag, e in (('prod', prod(expr)), ('pot', expr)):
        f = os.path.join(H, 'bch', '%s_%s.bch' % (name.split()[0], tag))
        open(f, 'w').write('variables\n' + ''.join('  x%d in [%r, %r];\n' % (i + 1, float(a), float(b)) for i in range(n)) + '\nminimize ' + e + ';\n\nconstraints\n  x1 <= %r;\nend\n' % (float(b) + 1))
        v = list(map(float, subprocess.run([BIN, f], capture_output=True, text=True).stdout.split()))
        out[tag] = v
    lo, hi = ref[name]['true_range']; w = hi - lo
    ov = lambda l, u: (1 - w / (u - l)) * 100
    r = ref[name]
    base = [r[k + '_product']['overestimation'] for k in ('faf2', 'skalna', 'exact')]
    q = [ov(out['prod'][2 + 2 * k], out['prod'][3 + 2 * k]) for k in range(6)]
    qp = [ov(out['pot'][2 + 2 * k], out['pot'][3 + 2 * k]) for k in range(6)]
    print('%-20s [%10.4g, %10.4g] | %6.1f %6.1f %6.1f | %s' % (name, lo, hi, base[0], base[1], base[2], ' '.join('%7.1f' % x for x in q)))
    rows.append((name, base, q, qp, out))
print('\ncon las potencias escritas con ^ (x^k con k >= 3 se trata como funcion):')
for name, base, q, qp, out in rows: print('%-20s %33s | %s' % (name, '', ' '.join('%7.1f' % x for x in qp)))
print('\ncontencion (el rango verdadero debe quedar dentro de cada cota):', all(out[t][2 + 2 * k] <= ref[name]['true_range'][0] + 1e-9 * max(1, abs(ref[name]['true_range'][0])) and out[t][3 + 2 * k] >= ref[name]['true_range'][1] * (1 - 1e-9) for name, base, q, qp, out in rows for t in ('prod', 'pot') for k in range(6)))
