"""Forma cuadratica general de Messine y Touhami (Reliable Computing 12, 2006), seccion 3, version real (dobles).
Dos puntos de la regla del producto estan incompletos en el texto impreso y se completaron de la unica forma valida:
el error simetrico por una constante (e_x |c_y| + e_y |c_x|) y el error simetrico por la diagonal (e_y sum|ax_ii| + ...)."""
import numpy as np
pos = lambda x: x if x > 0 else 0.0
neg = lambda x: -x if x < 0 else 0.0
class G:
    def __init__(s, n, A=None, b=None, c=0.0, ep=0.0, em=0.0, e=0.0):
        s.n = n; s.A = np.zeros((n, n)) if A is None else A; s.b = np.zeros(n) if b is None else b; s.c = c; s.ep = ep; s.em = em; s.e = e
    @staticmethod
    def var(n, i, lo, hi):
        g = G(n); g.c = 0.5 * (lo + hi); g.b[i] = 0.5 * (hi - lo); return g
    @staticmethod
    def const(n, a): return G(n, c=float(a))
    def __add__(s, o):
        o = o if isinstance(o, G) else G.const(s.n, o)
        return G(s.n, s.A + o.A, s.b + o.b, s.c + o.c, s.ep + o.ep, s.em + o.em, s.e + o.e)
    __radd__ = __add__
    def scale(s, a):
        if a >= 0: return G(s.n, a * s.A, a * s.b, a * s.c, a * s.ep, a * s.em, a * s.e)
        return G(s.n, a * s.A, a * s.b, a * s.c, -a * s.em, -a * s.ep, -a * s.e)
    def __neg__(s): return s.scale(-1.0)
    def __sub__(s, o): return s + (-(o if isinstance(o, G) else G.const(s.n, o)))
    def __rsub__(s, o): return (-s) + o
    def __mul__(s, o):
        if not isinstance(o, G): return s.scale(float(o))
        x, y, n = s, o, s.n
        A = y.c * x.A + x.c * y.A + np.outer(x.b, y.b); b = y.c * x.b + x.c * y.b; c = x.c * y.c
        ep = em = e = 0.0
        # 1. A_x por A_y
        for i in range(n):
            for j in range(n):
                if x.A[i, j] == 0: continue
                for k in range(n):
                    for l in range(n):
                        v = x.A[i, j] * y.A[k, l]
                        if v == 0: continue
                        signed = (i == j and k == l) or (i == k and j == l) or (i == l and j == k)   # eps_i^2 eps_j^2 >= 0
                        if signed: ep += pos(v); em += neg(v)
                        else: e += abs(v)
        # 2. b por A
        e += np.abs(x.b).sum() * np.abs(y.A).sum() + np.abs(y.b).sum() * np.abs(x.A).sum()
        # 3. A por errores
        dx, dy = np.diag(x.A), np.diag(y.A)
        for i in range(n):
            ep += x.ep * pos(dy[i]) + y.ep * pos(dx[i]) + x.em * neg(dy[i]) + y.em * neg(dx[i])
            em += x.em * pos(dy[i]) + y.em * pos(dx[i]) + x.ep * neg(dy[i]) + y.ep * neg(dx[i])
        offx = np.abs(x.A).sum() - np.abs(dx).sum(); offy = np.abs(y.A).sum() - np.abs(dy).sum()
        e += (y.ep + y.em + y.e) * (np.abs(x.b).sum() + offx) + (x.ep + x.em + x.e) * (np.abs(y.b).sum() + offy)
        e += y.e * np.abs(dx).sum() + x.e * np.abs(dy).sum()                      # completado
        # 4. errores por errores y por constantes
        ep += x.ep * pos(y.c) + y.ep * pos(x.c) + x.em * neg(y.c) + y.em * neg(x.c) + x.ep * y.ep + x.em * y.em
        em += x.ep * neg(y.c) + y.ep * neg(x.c) + x.em * pos(y.c) + y.em * pos(x.c) + x.ep * y.em + x.em * y.ep
        e += x.e * y.ep + x.e * y.em + y.e * x.ep + y.e * x.em + 2 * x.e * y.e
        e += x.e * abs(y.c) + y.e * abs(x.c)                                       # completado
        return G(n, A, b, c, ep, em, e)
    __rmul__ = __mul__
    def __pow__(s, k):
        r = s
        for _ in range(int(k) - 1): r = r * s
        return r
    def interval(s):
        d = np.diag(s.A); off = np.abs(s.A).sum() - np.abs(d).sum(); lin = np.abs(s.b).sum()
        lo = s.c - off - lin + sum(min(v, 0.0) for v in d) - s.em - s.e
        hi = s.c + off + lin + sum(max(v, 0.0) for v in d) + s.ep + s.e
        return lo, hi
def evalf(expr, box):
    n = len(box); env = {"x%d" % (i + 1): G.var(n, i, box[i][0], box[i][1]) for i in range(n)}
    return eval(expr.replace("^", "**"), {"__builtins__": {}}, env)
if __name__ == "__main__":
    g = evalf("x1*x1*x2 - x1*x2*x2", [(-1, 3), (-1, 3)]); print("Ejemplo 4.1  GQF", g.interval(), " publicado [-24, 24]")
    A = [[9,5,-6,5],[-1,-8,1,8],[8,0,9,-6],[8,5,6,0]]; b = [1,4,-8,8]
    ex = " + ".join("%g*x%d*x%d" % (A[i][j], i+1, j+1) for i in range(4) for j in range(4) if A[i][j]) + " + " + " + ".join("%g*x%d" % (b[i], i+1) for i in range(4)) + " - 3"
    print("Prop. 4.4    GQF", evalf(ex.replace("+ -", "- "), [(-0.1, 1.7)] * 4).interval(), " publicado [-92.171, 157.311]")
    A = [[-1.471,1.037,4.318,1.721,0.028,1.822],[3.131,-2.278,-0.340,3.381,2.094,-1.972],[-4.901,-3.011,-0.813,-4.803,-0.711,0.416],[-3.611,-4.847,3.462,1.812,-1.953,-3.491],[-2.972,2.467,0.251,-1.205,-3.103,1.979],[-3.012,-0.549,-2.973,3.318,-3.065,-1.216]]
    b = [3.600,3.536,0.935,-0.034,3.990,3.216]; X = [(-2.640,5.539),(-0.107,3.312),(-3.808,-0.396),(-3.294,3.976),(-6.099,2.285),(-1.171,2.532)]
    ex = " + ".join("%g*x%d*x%d" % (A[i][j], i+1, j+1) for i in range(6) for j in range(6)) + " + " + " + ".join("%g*x%d" % (b[i], i+1) for i in range(6))
    print("Ejemplo n=6  GQF", evalf(ex.replace("+ -", "- "), X).interval(), " publicado [-797.6, 722.8]")
