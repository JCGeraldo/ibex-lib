#!/usr/bin/env python3
"""Dominancia diagonal por SDP fuera del solver, sobre las subcajas de cajas.cpp (cajas.tsv).

Cota superior de z^T Q z en [-1,1]^m:  min sum d_i  con  D - Q semidefinida positiva y d >= 0  (dual de Shor);
entonces z^T Q z <= sum d_i z_i^2 <= sum d_i. La inferior es la misma con -Q. Se resuelve con un metodo de barrera
propio (Newton sobre t c^T d - logdet(D - Q) - sum log d_i), en dobles: es una medicion, no una cota rigurosa.

En una funcion puramente cuadratica la matriz en las variables, A = Q0 / (r0 r0^T), no cambia con la caja, y en una
subcaja de radios r es Q = A * (r r^T). Una d calculada en la raiz vale en cualquier subcaja reescalada:
d_i (r_i / r0_i)^2. Variantes:
  sdp        SDP resuelta en la subcaja (el techo de la dominancia diagonal)
  raiz       la d de la raiz, reescalada
  raiz+      la mejor de m+1 d de la raiz: la uniforme y, para cada variable, una con esa variable pesada 1/16
             (como si se fuera a bisectar dos veces)
  raiz&kn    raiz intersectada con el k-nomial de la subcaja (la propuesta: SDP en la raiz + q2kn)
  raiz+&kn   lo mismo con raiz+
uso: python3 sdp.py [cajas.tsv.gz] > sdp.tsv ; python3 sdp.py --tabla sdp.tsv.gz    (lee .tsv o .tsv.gz)
"""
import sys, math, collections, gzip
import numpy as np

def abrir(path): return gzip.open(path, 'rt') if path.endswith('.gz') else open(path)

def dominancia(Q, c):
    """min c^T d  s.a.  diag(d) - Q >= 0, d >= 0. Devuelve d (estrictamente factible)."""
    m = Q.shape[0]
    lam = np.linalg.eigvalsh(Q)[-1]
    sc = max(float(np.abs(Q).sum(axis=1).max()), 1e-300)
    d = np.full(m, max(lam, 0.0) + 0.1 * sc)
    def val(d, t):
        if (d <= 0).any(): return None
        try: Lc = np.linalg.cholesky(np.diag(d) - Q)
        except np.linalg.LinAlgError: return None
        return t * float(c @ d) - 2.0 * float(np.log(np.diag(Lc)).sum()) - float(np.log(d).sum())
    t = 1.0 / sc
    while True:
        for _ in range(60):
            S = np.linalg.inv(np.diag(d) - Q)
            g = t * c - np.diag(S) - 1.0 / d
            Hs = S * S + np.diag(1.0 / d ** 2)
            step = -np.linalg.solve(Hs, g)
            dec = -float(g @ step)
            if dec < 1e-10: break
            f0 = val(d, t); a = 1.0
            while True:
                f1 = val(d + a * step, t)
                if f1 is not None and f1 <= f0 - 0.25 * a * dec: break
                a *= 0.5
                if a < 1e-12: break
            if a < 1e-12: break
            d = d + a * step
        if 2 * m / t < 1e-7 * max(float(c @ d), 1e-12 * sc): return d
        t *= 8.0

def cotas(Q):
    """(L, U, e, d): sum e_i z_i^2 <= z^T Q z <= sum d_i z_i^2, con e <= 0 <= d."""
    one = np.ones(Q.shape[0]); d = dominancia(Q, one); e = -dominancia(-Q, one)
    return float(e.sum()), float(d.sum()), e, d

def main_calc(path):
    funcs = {}
    for line in abrir(path):
        p = line.rstrip('\n').split('\t')
        if p[0] == 'M':
            m = int(p[3]); r0 = np.array(p[4 + m:4 + 2 * m], float); Q0 = np.array(p[4 + 2 * m:], float).reshape(m, m)
            A = Q0 / np.outer(r0, r0)
            # certificados de la raiz, en las variables: uniforme y uno por variable (peso 1/16 en esa variable)
            cert = []
            for k in range(-1, m):
                wgt = np.ones(m)
                if k >= 0: wgt[k] = 1.0 / 16.0
                # min sum w_i d_i sobre la matriz de la raiz; d en las variables: d / r0^2
                d = dominancia(Q0, wgt); e = -dominancia(-Q0, wgt)
                cert.append((e / r0 ** 2, d / r0 ** 2))
            funcs[(p[1], p[2])] = (m, A, cert)
        else:
            m, A, cert = funcs[(p[1], p[2])]
            r = np.array(p[5:5 + m], float); b = list(map(float, p[5 + m:]))
            Q = A * np.outer(r, r)
            Ls, Us, _, _ = cotas(Q)
            r2 = r ** 2
            Lr, Ur = float(cert[0][0] @ r2), float(cert[0][1] @ r2)
            Lp, Up = max(float(c[0] @ r2) for c in cert), min(float(c[1] @ r2) for c in cert)
            print('\t'.join([p[1], p[2], p[3], p[4], str(m)] + ['%.12g' % x for x in b + [Ls, Us, Lr, Ur, Lp, Up]]))

def tabla(path):
    gm = lambda v: math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
    fam = lambda i: 'fqf' if i.startswith('fqf') else 'synq'
    R = []          # (instancia, funcion, politica, profundidad, variables, anchos)
    for line in abrir(path):
        p = line.split('\t'); x = list(map(float, p[5:]))
        iv = {'tt': x[0:2], 'kn': x[2:4], 'reuso': x[4:6], 'sdp': x[6:8], 'raiz': x[8:10], 'raiz+': x[10:12]}
        for a in ('sdp', 'raiz', 'raiz+'): iv[a + '&kn'] = [max(iv[a][0], iv['kn'][0]), min(iv[a][1], iv['kn'][1])]
        R.append((p[0], int(p[1]), int(p[2]), int(p[3]), int(p[4]), {k: v[1] - v[0] for k, v in iv.items()}))
    R = [r for r in R if r[5]['kn'] > 0]
    cols = ['tt', 'reuso', 'sdp', 'raiz', 'raiz+', 'sdp&kn', 'raiz&kn', 'raiz+&kn']
    print('subcajas: %d; funciones: %d. Ancho del resto dividido por el del k-nomial de la subcaja (media geometrica)' % (sum(r[2] >= 0 for r in R), len({(r[0], r[1]) for r in R})))
    def line(rows): return 'n=%5d ' % len(rows) + ' '.join('%9.3f' % gm([r[5][c] / r[5]['kn'] for r in rows]) for c in cols)
    head = '%-30s        ' % '' + ' '.join('%9s' % c for c in cols)
    for fa in ('synq', 'fqf'):
        print('\n== %s' % fa); print(head)
        rows = [r for r in R if fam(r[0]) == fa]
        print('%-30s %s' % ('caja raiz', line([r for r in rows if r[2] == -1])))
        for pol, name in ((0, 'al azar'), (1, 'concentradas')):
            for D in (2, 5, 10, 20, 40): print('%-30s %s' % ('%s, %d bisecciones' % (name, D), line([r for r in rows if r[2] == pol and r[3] == D])))
        print('%-30s %s' % ('todas las subcajas', line([r for r in rows if r[2] >= 0])))
    print('\n== por numero de variables de la funcion (todas las subcajas)'); print(head)
    for fa in ('synq', 'fqf'):
        for lo, hi in ((2, 3), (4, 5), (6, 8), (9, 10), (11, 20)):
            rows = [r for r in R if fam(r[0]) == fa and r[2] >= 0 and lo <= r[4] <= hi]
            if rows: print('%-30s %s' % ('%s, %d a %d variables' % (fa, lo, hi), line(rows)))
    print('\n== porcentaje de subcajas en que la interseccion con el k-nomial es mas angosta que el k-nomial en mas de 1 %, 5 % y 10 %')
    f = lambda v, th: 100.0 * sum(x < th for x in v) / len(v)
    for fa in ('synq', 'fqf'):
        rows = [r for r in R if fam(r[0]) == fa and r[2] >= 0]
        print('  %-5s' % fa + ''.join('   %s: %4.1f / %4.1f / %4.1f' % ((c,) + tuple(f([r[5][c] / r[5]['kn'] for r in rows], th) for th in (.99, .95, .90))) for c in ('raiz&kn', 'raiz+&kn', 'sdp&kn')))
    print('\n== cota inferior y superior por separado, todas las subcajas: |L| y U divididos por los del k-nomial no se informan;')
    print('   ancho de raiz dividido por ancho de sdp (lo que se pierde por no resolver la SDP en la subcaja):')
    for fa in ('synq', 'fqf'):
        for D in (2, 10, 40):
            rows = [r for r in R if fam(r[0]) == fa and r[2] >= 0 and r[3] == D and r[5]['sdp'] > 0]
            print('  %-5s %2d bisecciones: raiz/sdp %.3f   raiz+/sdp %.3f' % (fa, D, gm([r[5]['raiz'] / r[5]['sdp'] for r in rows]), gm([r[5]['raiz+'] / r[5]['sdp'] for r in rows])))

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--tabla':
        tabla(sys.argv[2])
    else:
        main_calc(sys.argv[1] if len(sys.argv) > 1 else 'cajas.tsv')
