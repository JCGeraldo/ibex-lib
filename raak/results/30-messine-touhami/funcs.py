"""Funciones de prueba de Messine y Touhami 2006 (ejemplos de la seccion 4 y tabla 1), una sola fuente."""
import re
A6 = [[-1.471,1.037,4.318,1.721,0.028,1.822],[3.131,-2.278,-0.340,3.381,2.094,-1.972],[-4.901,-3.011,-0.813,-4.803,-0.711,0.416],[-3.611,-4.847,3.462,1.812,-1.953,-3.491],[-2.972,2.467,0.251,-1.205,-3.103,1.979],[-3.012,-0.549,-2.973,3.318,-3.065,-1.216]]
b6 = [3.600,3.536,0.935,-0.034,3.990,3.216]
A4 = [[9,5,-6,5],[-1,-8,1,8],[8,0,9,-6],[8,5,6,0]]; b4 = [1,4,-8,8]
def quad(A, b, c):
    n = len(b)
    t = ["%r*x%d*x%d" % (float(A[i][j]), i + 1, j + 1) for i in range(n) for j in range(n) if A[i][j]] + ["%r*x%d" % (float(b[i]), i + 1) for i in range(n)]
    s = " + ".join(t) + (" + %r" % float(c) if c else "")
    return s.replace("+ -", "- ")
F2 = "x1^3*x2 + x2^2*x3*x4^2 - 2*x5^2*x1 + 3*x2*x4^2*x5"
FUNCS = [  # nombre, expresion con ^, caja, minimo publicado
 ("ej41", "x1^2*x2 - x1*x2^2", [(-1, 3)] * 2, None),
 ("prop44", quad(A4, b4, -3), [(-0.1, 1.7)] * 4, None),
 ("n6", quad(A6, b6, 0), [(-2.640,5.539),(-0.107,3.312),(-3.808,-0.396),(-3.294,3.976),(-6.099,2.285),(-1.171,2.532)], None),
 ("f1", "1 + (x1^2 + 2)*x2 + x1*x2^2", [(1, 2), (-10, 10)], -3.5),
 ("f2", F2, [(-10, 10)] * 5, -1042000),
 ("f3", "(x1 - 2*x2 - 7)^2 + (2*x1 + x2 - 5)^2", [(-2.5, 3.5), (-1.5, 4.5)], 0.45),
 ("f4", "(1 + (x1 + x2 + 1)^2*(19 - 14*x1 + 3*x1^2 - 14*x2 + 6*x1*x2 + 3*x2^2))*(30 + (2*x1 - 3*x2)^2*(18 - 32*x1 + 12*x1^2 + 48*x2 - 36*x1*x2 + 27*x2^2))", [(-2, 2)] * 2, 3),
 ("f5", "(x1 - 1)*(x1 + 2)*(x2 + 1)*(x2 - 2)*x3^2", [(-2, 2)] * 3, -36),
 ("f6", "4*x1^2 - 2*x1*x2 + 4*x2^2 - 2*x2*x3 + 4*x3^2 - 2*x3*x4 + 4*x4^2 + 2*x1 - x2 + 3*x3 + 5*x4", [(-1, 3), (-10, 10), (1, 4), (-1, 5)], 5.77),
 ("f7", F2 + " - 0.16666666666666666*x5^5*x4^3*x3^2", [(-10, 10)] * 5, -1667708716.3372),
 ("f8", "4*x1^2 - 2.1*x1^4 + 0.3333333333333333*x1^6 + x1*x2 - 4*x2^2 + 4*x2^4", [(-1000, 1000)] * 2, -1.03162845348366),
 ("f9", "4*x1^2 + 2*x2^2 - 5*x1^2*x3 + 6*x3*x4^2 - x4^3 + 3*x4*x2 - x3*x4 + 2*x1*x5 + 5*x5^2*x2", [(-10, 10)] * 5, -12001.8518518519),
 ("f10", "6.94*x1^4 + 0.96*x1^3 + 9.68*x1^2 + 4.16*x1 + 7.53*x2^4 - 7.68*x2^3 + 8.21*x2^2 - 1.75*x2 - 7.45*x1*x2 + 9.15*x1*x2^2 + 3.70*x1*x2^3 - 4.81*x1^2*x2 - 3.06*x1^2*x2^2 - 0.79*x1^3*x2 - 0.18", [(-50, 50)] * 2, -0.61585524178857),
]
def prod(expr):  # potencias de variables como productos explicitos
    return re.sub(r"x(\d)\^(\d)", lambda m: "*".join(["x" + m.group(1)] * int(m.group(2))), expr)
def bch(expr, box):
    v = "\n".join("x%d in [%r, %r];" % (i + 1, float(a), float(b)) for i, (a, b) in enumerate(box))
    return "variables\n%s\n\nminimize\n%s;\n\nconstraints\nx1 <= %r;\n\nend\n" % (v, expr, float(box[0][1]) + 1.0)
if __name__ == "__main__":
    import os
    os.makedirs("bch", exist_ok=True)
    for name, e, box, fs in FUNCS:
        open("bch/%s_prod.bch" % name, "w").write(bch(prod(e), box)); open("bch/%s_pow.bch" % name, "w").write(bch(e, box))
    print(len(FUNCS), "funciones")
