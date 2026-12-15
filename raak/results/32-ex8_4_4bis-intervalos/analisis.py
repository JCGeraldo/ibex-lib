#!/usr/bin/env python3
"""Lee filas.tsv (salida de diag) y tabula, por escala de la caja:
   hueco inferior = f(centro) - (c + L): cuanto queda la fila por debajo de f en el centro de la caja (0 es lo ideal);
   grosor = U - L.  'suma' es el objetivo evaluado completo; 'por cuadrado' suma las filas de los 12 cuadrados sueltos."""
import csv, collections
R = collections.defaultdict(dict)
for s, fn, m, c, sa, L, U in csv.reader(open('filas.tsv'), delimiter='\t'):
    R[(float(s), fn)][m] = tuple(map(float, (c, sa, L, U)))
scales = sorted({k[0] for k in R}, reverse=True)
M = ['af2', 'sh', 'exact', 'q2', 'q2kn', 'q2pc', 'q2full'] + [m for m in ('q2sq', 'q2pr') if any(m in d for d in R.values())]
terms = ['t%02d' % i for i in range(1, 13)]
def gap(d, m): return d['ref'][0] - (d[m][0] + d[m][2])
def thick(d, m): return d[m][3] - d[m][2]
print('== objetivo completo: hueco inferior en el centro (y entre parentesis, relativo al ancho del rango muestreado)')
print('%-7s %10s ' % ('escala', 'ancho f') + ' '.join('%18s' % m for m in M))
for s in scales:
    d = R[(s, 'suma')]; w = d['ref'][3] - d['ref'][2]
    print('%-7g %10.3g ' % (s, w) + ' '.join('%9.3g (%6.2f)' % (gap(d, m), gap(d, m) / w) for m in M))
print('\n== objetivo completo: grosor de la fila / ancho del rango muestreado')
for s in scales:
    d = R[(s, 'suma')]; w = d['ref'][3] - d['ref'][2]
    print('%-7g %10.3g ' % (s, w) + ' '.join('%18.2f' % (thick(d, m) / w) for m in M))
print('\n== suma de las filas de los 12 cuadrados sueltos: hueco inferior en el centro')
MM = M + ['cheb']
print('%-7s ' % 'escala' + ' '.join('%11s' % m for m in MM))
for s in scales:
    print('%-7g ' % s + ' '.join('%11.4g' % sum(gap(R[(s, t)], m) for t in terms) for m in MM))
print('\n== hueco inferior por cuadrado, caja inicial (escala 1) y escala 0.03')
for s in (1.0, 0.03):
    print('escala %g' % s)
    print('%-5s %10s ' % ('', 'f(centro)') + ' '.join('%10s' % m for m in ['sh', 'q2', 'q2kn', 'q2pc', 'cheb']))
    for t in terms:
        d = R[(s, t)]
        print('%-5s %10.4g ' % (t, d['ref'][0]) + ' '.join('%10.4g' % gap(d, m) for m in ['sh', 'q2', 'q2kn', 'q2pc', 'cheb']))
