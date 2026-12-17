#!/usr/bin/env python3
"""Conversor de las instancias de la biblioteca IQCP-MIQCP de A. Lambert (github.com/amelie-lambert/IQCP-MIQCP,
formato .dat) a Minibex (.bch), en su version continua (QCP): se ignora que las variables sean enteras.

    python3 lambert2bch.py entrada.dat [salida.bch]
    python3 lambert2bch.py --dir DIR_DAT DIR_BCH [--nmax 30]
    python3 lambert2bch.py --puntos entrada.dat K semilla     puntos y valores para comprobar con evalbch

EL FORMATO NO ESTA DOCUMENTADO en el repositorio. Lo que sigue es lo que se infiere de los archivos y del articulo
de Elloumi, Lambert, Neveu y Trombettoni (J. Global Optim. 91, 2025), y hay que confirmarlo con las autoras:
  linea 1:  n  n_enteras  0  0  0  m      (m restricciones cuadraticas de desigualdad; los tres ceros, sin uso visto)
  u / l:    cotas superiores e inferiores de las n variables
  Q:        numero de entradas y lineas "i j v", indices desde 0, matriz completa (los dos triangulos):
            objetivo  sum v x_i x_j  =  <Q, x x^T>
  c:        numero de entradas y lineas "i v": parte lineal del objetivo
  Dq:       numero de entradas y lineas "r i j v": restriccion r (desde 0), indices de variable DESDE 1,
            matriz completa. Se supone que el indice 0 es la coordenada homogenea (terminos lineales y constante);
            en los archivos vistos no aparece.
  eq:       numero de entradas y lineas "r v": lado derecho,  <D_r, x x^T> <= v
Cualquier otra seccion hace fallar la lectura, para no convertir algo que no se entiende.
"""
import os, sys, random

def leer(path):
    toks = open(path).read().split()
    pos = 0
    def nxt():
        nonlocal pos; pos += 1; return toks[pos - 1]
    n = int(nxt()); nint = int(nxt()); z = [int(nxt()) for _ in range(3)]; m = int(nxt())
    if any(z): raise ValueError('cabecera con campos no vistos antes: %s' % z)
    P = {'n': n, 'nint': nint, 'm': m, 'Q': {}, 'c': {}, 'D': [dict() for _ in range(m)], 'e': [None] * m, 'lin': [dict() for _ in range(m)], 'cte': [0.0] * m}
    while pos < len(toks):
        s = nxt()
        if s == 'u': P['ub'] = [float(nxt()) for _ in range(n)]
        elif s == 'l': P['lb'] = [float(nxt()) for _ in range(n)]
        elif s == 'Q':
            for _ in range(int(nxt())):
                i, j, v = int(nxt()), int(nxt()), float(nxt())
                k = (max(i, j), min(i, j)); P['Q'][k] = P['Q'].get(k, 0.0) + v
        elif s == 'c':
            for _ in range(int(nxt())):
                i, v = int(nxt()), float(nxt()); P['c'][i] = P['c'].get(i, 0.0) + v
        elif s == 'Dq':
            for _ in range(int(nxt())):
                r, i, j, v = int(nxt()), int(nxt()), int(nxt()), float(nxt())
                if i == 0 and j == 0: P['cte'][r] += v
                elif i == 0 or j == 0: P['lin'][r][max(i, j) - 1] = P['lin'][r].get(max(i, j) - 1, 0.0) + v
                else:
                    k = (max(i, j) - 1, min(i, j) - 1); P['D'][r][k] = P['D'][r].get(k, 0.0) + v
        elif s == 'eq':
            for _ in range(int(nxt())):
                r, v = int(nxt()), float(nxt()); P['e'][r] = v
        else: raise ValueError('seccion desconocida: %r' % s)
    if any(e is None for e in P['e']): raise ValueError('restriccion sin lado derecho')
    if any(i >= n or j >= n for (i, j) in P['Q']) or any(i >= n for D in P['D'] for (i, j) in D): raise ValueError('indice fuera de rango')
    return P

def valor(Q, lin, cte, x):
    """sum de las entradas fusionadas: (i,j) con i>=j guarda Q_ij + Q_ji (o Q_ii)."""
    return sum(v * x[i] * x[j] for (i, j), v in Q.items()) + sum(v * x[i] for i, v in lin.items()) + cte

def num(v):
    s = repr(float(v)); return '(' + s + ')' if v < 0 else s

def expresion(Q, lin, cte):
    T = ['%s*x%d^2' % (num(v), i + 1) if i == j else '%s*x%d*x%d' % (num(v), j + 1, i + 1) for (i, j), v in sorted(Q.items()) if v != 0]
    T += ['%s*x%d' % (num(v), i + 1) for i, v in sorted(lin.items()) if v != 0]
    if cte != 0: T.append(num(cte))
    if not T: return '0'
    lineas, cur = [], ''
    for t in T:
        if cur and len(cur) + len(t) > 108: lineas.append(cur); cur = ''
        cur += (' + ' if cur else '') + t
    lineas.append(cur)
    return '\n    + '.join(lineas)

def convertir(P, nombre):
    L = ['// %s (biblioteca IQCP-MIQCP de A. Lambert), version continua: %d variables, %d restricciones cuadraticas.' % (nombre, P['n'], P['m']),
         '// Convertido por lambert2bch.py con el formato INFERIDO que describe ese archivo; sin confirmar con las autoras.',
         'variables']
    for i in range(P['n']): L.append('  x%d in [%s, %s];' % (i + 1, repr(P['lb'][i]), repr(P['ub'][i])))
    L += ['', 'minimize ' + expresion(P['Q'], P['c'], 0.0) + ';', '', 'constraints']
    for r in range(P['m']): L.append('  %s <= %s;' % (expresion(P['D'][r], P['lin'][r], P['cte'][r]), num(P['e'][r])))
    L.append('end')
    return '\n'.join(L) + '\n'

def puntos(P, K, semilla):
    rng = random.Random(semilla)
    for _ in range(K):
        x = [P['lb'][i] + (P['ub'][i] - P['lb'][i]) * rng.random() for i in range(P['n'])]
        print(' '.join(repr(v) for v in x + [valor(P['Q'], P['c'], 0.0, x)] + [valor(P['D'][r], P['lin'][r], P['cte'][r], x) - P['e'][r] for r in range(P['m'])]))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--puntos': puntos(leer(a[1]), int(a[2]), int(a[3]))
    elif a and a[0] == '--dir':
        src, dst = a[1], a[2]; nmax = int(a[a.index('--nmax') + 1]) if '--nmax' in a else 30
        os.makedirs(dst, exist_ok=True); filas = []
        for f in sorted(os.listdir(src)):
            if not f.endswith('.dat'): continue
            try: P = leer(os.path.join(src, f))
            except Exception as e: filas.append((f[:-4], '', '', 'no se pudo leer: %s' % e)); continue
            if P['n'] > nmax: filas.append((f[:-4], P['n'], P['m'], 'mas de %d variables' % nmax)); continue
            open(os.path.join(dst, f[:-4] + '.bch'), 'w').write(convertir(P, f[:-4])); filas.append((f[:-4], P['n'], P['m'], 'convertida'))
        with open(os.path.join(dst, 'manifiesto.csv'), 'w') as fh:
            fh.write('instancia,variables,restricciones,estado\n')
            for r in filas: fh.write(','.join(str(x) for x in r) + '\n')
        print('%d archivos; convertidas %d' % (len(filas), sum(r[3] == 'convertida' for r in filas)))
    else:
        txt = convertir(leer(a[0]), os.path.basename(a[0])[:-4])
        (open(a[1], 'w') if len(a) > 1 else sys.stdout).write(txt)
