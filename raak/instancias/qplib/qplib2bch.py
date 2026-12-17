#!/usr/bin/env python3
"""Conversor de instancias QPLIB (formato .qplib) a Minibex (.bch), para IbexOpt.

    python3 qplib2bch.py entrada.qplib [salida.bch]         una instancia
    python3 qplib2bch.py --dir DIR_QPLIB DIR_BCH [--nmax 60] [--relajar-binarias] [--no-acotadas]
    python3 qplib2bch.py --verificar DIR_QPLIB              compara cada instancia con su solucion publicada: necesita
                                                            DIR_QPLIB/qplib.solu y DIR_QPLIB/sol/NOMBRE.sol
    python3 qplib2bch.py --puntos entrada.qplib K semilla   K puntos de la caja y, en cada uno, el objetivo y el
                                                            residuo g - cota de cada restriccion escrita, en el
                                                            orden del .bch (para comprobarlo con evalbch.cpp)

Formato QPLIB (Furini y otros, Math. Prog. Comp. 11, 2019, apendice B): tipo OVC con
  O objetivo: L lineal, D/C/Q cuadratico;  V variables: C continuas, B binarias, M mixtas, I enteras, G generales;
  C restricciones: N ninguna, B caja, L lineales, D/C/Q cuadraticas.
El objetivo es  1/2 x^T Q0 x + b0^T x + q0  y cada restriccion  cl_i <= 1/2 x^T Qi x + bi^T x <= cu_i ; las matrices
vienen por triangulo inferior, con indices desde 1.

CONVENCION DE LOS TERMINOS CRUZADOS. Cada entrada listada (i, j, v) aporta  1/2 v x_i x_j, tambien fuera de la
diagonal: no hay que simetrizarla (eso la contaria dos veces). Esta comprobado con las soluciones publicadas: con
esta lectura las 31 instancias convertidas reproducen el mejor valor conocido (qplib.solu) con su punto (sol/*.sol)
factible; con la lectura simetrica (v x_i x_j fuera de la diagonal), ninguna. Ver --verificar.

Que escribe:
  - cada termino cuadratico como monomio (c*xi^2, c*xi*xj con el coeficiente ya fusionado), y los lineales;
  - "maximize" como minimize del objetivo cambiado de signo (queda anotado en la cabecera);
  - cl <= g <= cu como una igualdad si cl = cu, y si no como una o dos desigualdades; las cotas infinitas se omiten;
  - los numeros con 17 digitos significativos.
Que descarta (devuelve el motivo): variables enteras o binarias (salvo --relajar-binarias, que las deja continuas
en [0, 1]: es otro problema, la relajacion continua), y cajas no acotadas (salvo --no-acotadas, que escribe las
cotas infinitas como -oo y +oo; el solver solo puede trabajar si la propagacion de las restricciones las acota).
"""
import io, os, sys, random


def leer(path):
    """Lee un .qplib. Devuelve un dict con n, m, sentido, Q0 (dict (i,j)->v, i>=j), b0 (lista), q0, Qc (lista de
    dicts), bc (lista de dicts j->v), cl, cu, lb, ub, vtype (0 continua, 1 entera, 2 binaria), inf."""
    toks = []
    for line in io.open(path, encoding='utf-8', errors='replace'):
        t = line.split('#', 1)[0].split()
        if t: toks.append(t)
    it = iter(toks)
    nxt = lambda: next(it)
    P = {'nombre': nxt()[0]}
    tipo = nxt()[0].upper(); O, V, C = tipo[0], tipo[1], tipo[2]
    P['tipo'] = tipo
    P['sentido'] = nxt()[0].lower()
    n = int(nxt()[0]); m = 0
    if C not in 'NB': m = int(nxt()[0])
    P['n'], P['m'] = n, m
    Q0 = {}
    if O != 'L':
        for _ in range(int(nxt()[0])):
            t = nxt(); i, j, v = int(t[0]) - 1, int(t[1]) - 1, float(t[2])
            if i < j: i, j = j, i
            Q0[(i, j)] = Q0.get((i, j), 0.0) + v
    def vector(size, conv=float):
        d = conv(nxt()[0]); v = [d] * size
        for _ in range(int(nxt()[0])):
            t = nxt(); v[int(t[0]) - 1] = conv(t[1])
        return v
    P['Q0'] = Q0; P['b0'] = vector(n); P['q0'] = float(nxt()[0])
    Qc = [dict() for _ in range(m)]; bc = [dict() for _ in range(m)]
    if m > 0:
        if C in 'DCQ':
            for _ in range(int(nxt()[0])):
                t = nxt(); c, i, j, v = int(t[0]) - 1, int(t[1]) - 1, int(t[2]) - 1, float(t[3])
                if i < j: i, j = j, i
                Qc[c][(i, j)] = Qc[c].get((i, j), 0.0) + v
        for _ in range(int(nxt()[0])):
            t = nxt(); c, j, v = int(t[0]) - 1, int(t[1]) - 1, float(t[2])
            bc[c][j] = bc[c].get(j, 0.0) + v
    P['Qc'], P['bc'] = Qc, bc
    P['inf'] = inf = float(nxt()[0])
    P['cl'] = vector(m) if m > 0 else []
    P['cu'] = vector(m) if m > 0 else []
    if V == 'B': P['lb'], P['ub'] = [0.0] * n, [1.0] * n
    else: P['lb'] = vector(n); P['ub'] = vector(n)
    if V in 'MG': P['vtype'] = vector(n, int)
    else: P['vtype'] = [{'C': 0, 'I': 1, 'B': 2}[V]] * n
    return P


def valor(Q, b, x):
    """Forma cuadratica del archivo: cada entrada listada (i, j, v) aporta 1/2 v x_i x_j; mas b^T x (b lista o dict)."""
    s = 0.0
    for (i, j), v in Q.items(): s += 0.5 * v * x[i] * x[j]
    if isinstance(b, dict): s += sum(v * x[j] for j, v in b.items())
    else: s += sum(v * xi for v, xi in zip(b, x))
    return s


def num(v):
    s = repr(float(v))
    return '(' + s + ')' if v < 0 else s


def expresion(Q, b, cte=0.0, signo=1.0):
    """Texto Minibex de signo*(1/2 x^T Q x + b^T x + cte), en monomios; variables x1..xn."""
    T = []
    for (i, j), v in sorted(Q.items()):
        c = signo * 0.5 * v
        if c == 0: continue
        T.append('%s*x%d^2' % (num(c), i + 1) if i == j else '%s*x%d*x%d' % (num(c), j + 1, i + 1))
    items = sorted(b.items()) if isinstance(b, dict) else list(enumerate(b))
    for j, v in items:
        if v != 0: T.append('%s*x%d' % (num(signo * v), j + 1))
    if cte != 0: T.append(num(signo * cte))
    if not T: return '0'
    lineas, cur = [], ''
    for t in T:                                   # lineas de menos de ~110 caracteres
        if cur and len(cur) + len(t) > 108: lineas.append(cur); cur = ''
        cur += (' + ' if cur else '') + t
    lineas.append(cur)
    return '\n    + '.join(lineas)


def escritas(P):
    """Restricciones tal como se escriben: (indice, operador, cota). cl = cu da una igualdad."""
    out, inf = [], P['inf']
    for c in range(P['m']):
        lo, hi = P['cl'][c], P['cu'][c]
        if lo > -inf and hi < inf and lo == hi: out.append((c, '=', lo))
        else:
            if hi < inf: out.append((c, '<=', hi))
            if lo > -inf: out.append((c, '>=', lo))
    return out


def convertir(P, relajar_binarias=False, no_acotadas=False):
    """Devuelve (texto, None) o (None, motivo del descarte)."""
    n, m, inf = P['n'], P['m'], P['inf']
    if any(t == 1 for t in P['vtype']): return None, 'variables enteras'
    if any(t == 2 for t in P['vtype']) and not relajar_binarias: return None, 'variables binarias'
    lb, ub = list(P['lb']), list(P['ub'])
    for i in range(n):
        if P['vtype'][i] == 2: lb[i], ub[i] = 0.0, 1.0
    libre = any(l <= -inf or u >= inf for l, u in zip(lb, ub))
    if libre and not no_acotadas: return None, 'caja no acotada'
    mx = P['sentido'].startswith('max')
    L = ['// %s (QPLIB, tipo %s): %d variables, %d restricciones. Convertido por qplib2bch.py.' % (P['nombre'], P['tipo'], n, m)]
    if mx: L.append('// El original es de maximizacion: aqui se minimiza el objetivo cambiado de signo.')
    if any(t == 2 for t in P['vtype']): L.append('// Las variables binarias quedaron continuas en [0, 1] (relajacion continua).')
    L.append('variables')
    if libre: L.append('// Hay variables con cotas infinitas en el original.')
    cota = lambda v: '-oo' if v <= -inf else '+oo' if v >= inf else repr(float(v))
    for i in range(n): L.append('  x%d in [%s, %s];' % (i + 1, cota(lb[i]), cota(ub[i])))
    L.append(''); L.append('minimize ' + expresion(P['Q0'], P['b0'], P['q0'], -1.0 if mx else 1.0) + ';')
    C = []
    for c, op, cota in escritas(P):
        C.append('  %s %s %s;' % (expresion(P['Qc'][c], P['bc'][c]), op, num(cota)))
    if C: L.append(''); L.append('constraints'); L += C
    L.append('end')
    return '\n'.join(L) + '\n', None


def verificar(src):
    """Evalua cada instancia en su solucion publicada: el objetivo debe dar el mejor valor conocido y el punto debe
    ser factible. En los .sol las variables se llaman x2, x3, ... (x_k es la variable k-1 del .qplib); las que
    valen cero pueden no venir."""
    import re
    best = {}
    for l in open(os.path.join(src, 'qplib.solu')):
        t = l.split()
        if len(t) >= 3 and t[0] == '=best=': best[t[1]] = float(t[2])
    bien = mal = 0
    for f in sorted(os.listdir(src)):
        if not f.endswith('.qplib'): continue
        nombre = f[:-6]; sol = os.path.join(src, 'sol', nombre + '.sol')
        if not os.path.exists(sol) or nombre not in best: continue
        P = leer(os.path.join(src, f)); x = [0.0] * P['n']
        for l in open(sol):
            t = l.split()
            if len(t) >= 2 and re.match(r'^[xbi]\d+$', t[0]) and 0 <= int(t[0][1:]) - 2 < P['n']: x[int(t[0][1:]) - 2] = float(t[1])
        fo = valor(P['Q0'], P['b0'], x) + P['q0']
        viol = 0.0
        for c, op, cota in escritas(P):
            g = valor(P['Qc'][c], P['bc'][c], x)
            viol = max(viol, abs(g - cota) if op == '=' else max(0.0, g - cota) if op == '<=' else max(0.0, cota - g))
        err = abs(fo - best[nombre]) / max(1.0, abs(best[nombre]))
        ok = err < 1e-6 and viol < 1e-5
        bien += ok; mal += not ok
        print('%-11s n=%3d m=%3d  objetivo %.10g (mejor conocido %.10g, dif. relativa %.1e)  violacion %.1e  %s' % (nombre, P['n'], P['m'], fo, best[nombre], err, viol, 'OK' if ok else 'DIFIERE'))
    print('comprobadas: %d bien, %d con diferencias' % (bien, mal))


def puntos(P, K, semilla):
    """K puntos al azar de la caja; por cada uno, una linea: x1..xn  objetivo(minimizado)  residuos."""
    rng = random.Random(semilla); n = P['n']; sg = -1.0 if P['sentido'].startswith('max') else 1.0
    inf = P['inf']
    lb = [0.0 if t == 2 else l for l, t in zip(P['lb'], P['vtype'])]; ub = [1.0 if t == 2 else u for u, t in zip(P['ub'], P['vtype'])]
    for i in range(n):                            # cotas infinitas: un tramo de largo 1 para poder muestrear
        if lb[i] <= -inf and ub[i] >= inf: lb[i], ub[i] = -1.0, 1.0
        elif ub[i] >= inf: ub[i] = lb[i] + 1.0
        elif lb[i] <= -inf: lb[i] = ub[i] - 1.0
    for _ in range(K):
        x = [lb[i] + (ub[i] - lb[i]) * rng.random() for i in range(n)]
        f = sg * (valor(P['Q0'], P['b0'], x) + P['q0'])
        g = [valor(P['Qc'][c], P['bc'][c], x) - cota for c, op, cota in escritas(P)]
        print(' '.join(repr(v) for v in x + [f] + g))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--verificar':
        verificar(a[1])
    elif a and a[0] == '--puntos':
        puntos(leer(a[1]), int(a[2]), int(a[3]))
    elif a and a[0] == '--dir':
        src, dst = a[1], a[2]; nmax = int(a[a.index('--nmax') + 1]) if '--nmax' in a else 60
        relax = '--relajar-binarias' in a; noac = '--no-acotadas' in a
        os.makedirs(dst, exist_ok=True); filas = []
        for f in sorted(os.listdir(src)):
            if not f.endswith('.qplib'): continue
            try: P = leer(os.path.join(src, f))
            except Exception as e:
                filas.append((f[:-6], '', '', '', 'no se pudo leer: %r' % (e,))); continue
            if P['n'] > nmax: filas.append((P['nombre'], P['tipo'], P['n'], P['m'], 'mas de %d variables' % nmax)); continue
            txt, motivo = convertir(P, relax, noac)
            if txt is None: filas.append((P['nombre'], P['tipo'], P['n'], P['m'], motivo)); continue
            open(os.path.join(dst, P['nombre'] + '.bch'), 'w').write(txt)
            libre = any(l <= -P['inf'] or u >= P['inf'] for l, u, t in zip(P['lb'], P['ub'], P['vtype']) if t != 2)
            filas.append((P['nombre'], P['tipo'], P['n'], P['m'], 'convertida (caja no acotada)' if libre else 'convertida'))
        with open(os.path.join(dst, 'manifiesto.csv'), 'w') as fh:
            fh.write('instancia,tipo,variables,restricciones,estado\n')
            for r in filas: fh.write(','.join(str(x) for x in r) + '\n')
        print('%d archivos; convertidas %d' % (len(filas), sum(str(r[4]).startswith('convertida') for r in filas)))
    else:
        P = leer(a[0]); txt, motivo = convertir(P, '--relajar-binarias' in a, '--no-acotadas' in a)
        if txt is None: sys.exit('descartada: ' + motivo)
        out = a[1] if len(a) > 1 and not a[1].startswith('--') else None
        (open(out, 'w') if out else sys.stdout).write(txt)
