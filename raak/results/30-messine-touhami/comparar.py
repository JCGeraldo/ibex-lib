import sys, subprocess, math, random
sys.path.insert(0, '.')
import numpy as np
from gqf import evalf
from funcs import FUNCS, prod
def ours(name, sp, boxes=None):
    args = ["./q2box", "bch/%s_%s.bch" % (name, sp)]
    if boxes is not None:
        open("boxes.txt", "w").write("\n".join(" ".join("%.17g %.17g" % b for b in box) for box in boxes) + "\n"); args.append("boxes.txt")
    out = subprocess.run(args, capture_output=True, text=True).stdout.strip().split("\n")
    return [[float(v) for v in l.split()] for l in out]
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v))
print("== caja inicial: intervalo de f (forma sola)")
for name, e, box, fs in FUNCS:
    g = evalf(prod(e), box); glo, ghi = g.interval()
    # atribucion en la forma de MT: cruces fusionados
    As = g.A + g.A.T; d = np.diag(g.A); offm = sum(abs(As[i, j]) for i in range(g.n) for j in range(i + 1, g.n)); lin = np.abs(g.b).sum()
    mlo = g.c - offm - lin + sum(min(v, 0) for v in d) - g.em - g.e; mhi = g.c + offm + lin + sum(max(v, 0) for v in d) + g.ep + g.e
    print("%-7s f*=%s" % (name, fs))
    print("   MT06 GQF              [%.6g, %.6g]   (cruces fusionados: [%.6g, %.6g]; errores e+ %.4g e- %.4g e %.4g)" % (glo, ghi, mlo, mhi, g.ep, g.em, g.e))
    for sp in ("prod", "pow"):
        r = ours(name, sp)[0]
        print("   nuestro (%s)  q2 [%.6g, %.6g]  q2kn [%.6g, %.6g]  q2pc [%.6g, %.6g]  q2full [%.6g, %.6g]  | nodo [%.6g, %.6g]  simbolos de error %d" % (sp, r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[0], r[1], int(r[10])))
print("\n== subcajas aleatorias: ancho nuestro / ancho GQF (media geometrica, 200 cajas por escala); y fraccion con cota inferior mejor que GQF")
random.seed(1)
for name, e, box, fs in FUNCS:
    for s in (1.0, 0.1, 0.01):
        boxes = []
        for _ in range(200 if s < 1 else 1):
            b = []
            for lo, hi in box:
                w = (hi - lo) * s; a = lo + (hi - lo - w) * random.random(); b.append((a, a + w))
            boxes.append(b)
        G = [evalf(prod(e), b).interval() for b in boxes]
        line = "%-7s escala %-5g" % (name, s)
        for sp in ("prod", "pow"):
            R = ours(name, sp, boxes)
            for k, nm in ((2, "q2"), (4, "q2kn"), (6, "q2pc"), (8, "q2full")):
                rat = [(r[k + 1] - r[k]) / (g[1] - g[0]) for r, g in zip(R, G) if g[1] > g[0] and r[k + 1] > r[k]]
                better = sum(r[k] >= g[0] - 1e-9 * abs(g[0]) for r, g in zip(R, G)) / len(R)
                line += "  %s/%s %.3f (%.0f%%)" % (nm, sp, gm(rat), 100 * better)
        print(line)
