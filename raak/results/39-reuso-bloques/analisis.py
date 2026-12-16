#!/usr/bin/env python3
"""Lee filas.tsv (salida de reuso) y compara, por familia y profundidad, el resto acotado con bloques buscados en la
subcaja (nuevo), con los bloques de la raiz reescalados (reuso) y con los de la raiz mas busqueda (mixto)."""
import csv, collections, math, os
H = os.path.dirname(os.path.abspath(__file__))
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
med = lambda v: sorted(v)[len(v) // 2] if v else float('nan')
fam = lambda i: 'fqf' if i.startswith('fqf') else 'synq'
F = []; T = []
for r in csv.reader(open(os.path.join(H, 'filas.tsv')), delimiter='\t'):
    if r[0] == 'F': F.append((r[1], int(r[2]), int(r[3]), int(r[4])) + tuple(map(float, r[5:])))
    else: T.append((r[1],) + tuple(map(int, r[2:])))
print('instancias: %d (%s); funciones cuadraticas puras: %d; subcajas: %d' % (len(T), dict(collections.Counter(fam(t[0]) for t in T)), len({(f[0], f[1]) for f in F}), len(F)))
W = lambda f, k: f[5 + 2 * k] - f[4 + 2 * k]          # k: 0 tt, 1 nuevo, 2 reuso, 3 mixto
def line(rows):
    ok = [f for f in rows if W(f, 1) > 0]
    rr = [W(f, 2) / W(f, 1) for f in ok]; rm = [W(f, 3) / W(f, 1) for f in ok]; rt = [W(f, 0) / W(f, 1) for f in ok]
    # del terreno que el k-nomial nuevo le gana al termino a termino, cuanto conserva el reuso
    keep = [(W(f, 0) - W(f, 2)) / (W(f, 0) - W(f, 1)) for f in ok if W(f, 0) - W(f, 1) > 1e-9 * W(f, 0)]
    return 'n=%5d  tt/nuevo %.3f  reuso/nuevo %.3f (mediana %.3f; peor >1 %%: %4.1f %%, >10 %%: %4.1f %%, mejor >1 %%: %4.1f %%)  mixto/nuevo %.3f  ganancia conservada %.2f' % (
        len(ok), gm(rt), gm(rr), med(rr), 100 * sum(x > 1.01 for x in rr) / len(rr), 100 * sum(x > 1.10 for x in rr) / len(rr), 100 * sum(x < 0.99 for x in rr) / len(rr), gm(rm), sum(keep) / max(len(keep), 1))
for fa in ('synq', 'fqf'):
    print('\n== %s (ancho del resto, medias geometricas)' % fa)
    for pol, name in ((0, 'bisecciones al azar'), (1, 'bisecciones concentradas en un tercio de las variables')):
        print(' ', name)
        for D in sorted({f[3] for f in F}):
            print('    prof. %2d  %s' % (D, line([f for f in F if fam(f[0]) == fa and f[2] == pol and f[3] == D])))
    print('  todas      %s' % line([f for f in F if fam(f[0]) == fa]))
print('\n== tiempo por evaluacion (microsegundos, total / evaluaciones)')
for fa in ('synq', 'fqf'):
    t = [x for x in T if fam(x[0]) == fa]; n = sum(x[1] for x in t)
    if n: print('  %-5s evaluar la forma %.1f | cierre: termino a termino %.2f, nuevo %.2f, reuso %.2f, mixto %.2f' % ((fa,) + tuple(sum(x[k] for x in t) / n / 1000 for k in (6, 5, 2, 3, 4))))
for nn in ('n03', 'n05', 'n08', 'n10', 'n20'):
    t = [x for x in T if '_' + nn + '_' in x[0]]; n = sum(x[1] for x in t)
    if n: print('  %-5s evaluar %.1f | nuevo %.2f, reuso %.2f  -> el reuso ahorra %.1f %% de evaluar + cerrar' % (nn, sum(x[6] for x in t) / n / 1000, sum(x[2] for x in t) / n / 1000, sum(x[3] for x in t) / n / 1000,
                                                                              100 * (sum(x[2] for x in t) - sum(x[3] for x in t)) / (sum(x[6] for x in t) + sum(x[5] for x in t) + sum(x[2] for x in t))))
