"""af2, sh y q2kn a 1800 s en una sesion (221 problemas). uso: python3 analisis.py [carpeta] [csv de los cuatro cierres]"""
import csv, collections, math, sys, os
O = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
def load(p): return list(csv.DictReader(open(p)))
def gm(v): return math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
FAM = lambda r: {"sinteticas": "synq", "sinteticas-log": "synl", "sinteticas-fun": "synt", "fqf": "fqf", "medium": "ibex", "hard": "ibex", "reales": "ibex"}.get(r["conjunto"], r["conjunto"])
def table(rows):
    d = collections.defaultdict(dict)
    for r in rows: d[r["instancia"]][r["config"]] = r
    return d
CONFIGS = ("af2", "sh", "q2kn")
d = table(load(os.path.join(O, "e1/opt.csv"))); d = {i: c for i, c in d.items() if all(k in c for k in CONFIGS)}
print("===== Optimizacion, 1800 s (%d instancias completas)" % len(d))
fam = {i: FAM(d[i]["af2"]) for i in d}; fams = sorted(set(fam.values()))
print("instancias por familia: %s" % ", ".join("%s %d" % (f, sum(v == f for v in fam.values())) for f in fams))
for c in CONFIGS:
    print("   %-5s resueltas %3d | %s" % (c, sum(d[i][c]["estado"] == "SUCCESS" for i in d), "  ".join("%s %d" % (f, sum(d[i][c]["estado"] == "SUCCESS" for i in d if fam[i] == f)) for f in fams)))
print("otros estados:", {c: dict(collections.Counter(d[i][c]["estado"] for i in d if d[i][c]["estado"] != "SUCCESS")) for c in CONFIGS})
inc = []
for i, cs in d.items():
    ok = [r for r in cs.values() if r["estado"] == "SUCCESS" and r["f_lb"] and r["f_ub"]]
    if len(ok) < 2: continue
    lb = max(float(r["f_lb"]) for r in ok); ub = min(float(r["f_ub"]) for r in ok)
    if lb > ub + 1e-6 * max(1.0, abs(ub)) + 2e-7: inc.append((i, lb, ub))
print("inconsistencias de optimo:", len(inc), inc[:10])
print("CPU total (h):", {c: round(sum(float(d[i][c]["cpu_s"] or 0) for i in d) / 3600, 1) for c in CONFIGS})
print("resueltas dentro de T segundos de CPU:")
for T in (30, 300, 900, 1800): print("   T=%4d  " % T + "  ".join("%s %d" % (c, sum(d[i][c]["estado"] == "SUCCESS" and float(d[i][c]["cpu_s"]) <= T for i in d)) for c in CONFIGS))
def compare(a, b, subset=None, tag=""):
    ids = [i for i in d if subset is None or i in subset]
    both = [i for i in ids if d[i][a]["estado"] == "SUCCESS" and d[i][b]["estado"] == "SUCCESS"]
    onlya = sorted(i for i in ids if d[i][a]["estado"] == "SUCCESS" and d[i][b]["estado"] != "SUCCESS")
    onlyb = sorted(i for i in ids if d[i][b]["estado"] == "SUCCESS" and d[i][a]["estado"] != "SUCCESS")
    print("\n%s / %s %s: ambas %d; solo %s %d; solo %s %d" % (b, a, tag, len(both), a, len(onlya), b, len(onlyb)))
    if onlya: print("   solo %s: %s" % (a, onlya))
    byf = collections.defaultdict(list)
    for i in both:
        x = (i, max(int(d[i][a]["celdas"]), 1), max(int(d[i][b]["celdas"]), 1), max(float(d[i][a]["cpu_s"]), 1e-4), max(float(d[i][b]["cpu_s"]), 1e-4))
        byf[fam[i]].append(x); byf["TODAS"].append(x)
    for f in sorted(byf):
        v = byf[f]; cr = [x[2] / x[1] for x in v]; win = sum(c < 0.95 for c in cr); lose = sum(c > 1.05 for c in cr)
        line = "   %-6s n=%3d celdas %.3f tiempo %.3f (celdas: gana %d, empata %d, pierde %d; min %.3f max %.2f)" % (f, len(v), gm(cr), gm([x[4] / x[3] for x in v]), win, len(v) - win - lose, lose, min(cr), max(cr))
        hard = [x for x in v if max(x[3], x[4]) >= 30.0]
        if hard: line += " | >=30 s: n=%d celdas %.3f tiempo %.3f" % (len(hard), gm([x[2] / x[1] for x in hard]), gm([x[4] / x[3] for x in hard]))
        big = [x for x in v if x[3] >= 1.0 and x[4] >= 1.0]
        if big: line += " | t/celda (>=1 s, n=%d) %.3f" % (len(big), gm([(x[4] / x[2]) / (x[3] / x[1]) for x in big]))
        print(line)
    worst = sorted(byf["TODAS"], key=lambda x: -x[2] / x[1])[:6]
    print("   donde mas pierde %s: %s" % (b, [(x[0], x[1], x[2]) for x in worst if x[2] / x[1] > 1.05]))
    none = [i for i in ids if d[i][a]["estado"] == "TIME" and d[i][b]["estado"] == "TIME" and d[i][a]["f_lb"] and d[i][b]["f_lb"]]
    if none:
        wa = sum(float(d[i][a]["f_lb"]) > float(d[i][b]["f_lb"]) + 1e-9 for i in none); wb = sum(float(d[i][b]["f_lb"]) > float(d[i][a]["f_lb"]) + 1e-9 for i in none)
        print("   ninguna termina: %d; mejor cota inferior %s %d, %s %d" % (len(none), a, wa, b, wb))
compare("af2", "sh"); compare("af2", "q2kn"); compare("sh", "q2kn")
allthree = {i for i in d if all(d[i][c]["estado"] == "SUCCESS" for c in CONFIGS)}
print("\n--- sobre las %d que resuelven las tres" % len(allthree))
compare("af2", "sh", allthree, "(tres)"); compare("af2", "q2kn", allthree, "(tres)"); compare("sh", "q2kn", allthree, "(tres)")
# q2kn frente a la sesion de los cuatro cierres
if len(sys.argv) > 2:
    e = table(load(sys.argv[2])); b = [i for i in d if i in e and "q2kn" in e[i] and d[i]["q2kn"]["estado"] == "SUCCESS" and e[i]["q2kn"]["estado"] == "SUCCESS"]
    same = sum(d[i]["q2kn"]["celdas"] == e[i]["q2kn"]["celdas"] for i in b)
    tr = [max(float(d[i]["q2kn"]["cpu_s"]), 1e-4) / max(float(e[i]["q2kn"]["cpu_s"]), 1e-4) for i in b if float(e[i]["q2kn"]["cpu_s"]) >= 1]
    print("\nq2kn en esta sesion frente a la de los cuatro cierres: resuelven ambas %d, mismas celdas %d, tiempo (>=1 s, n=%d) %.3f; resueltas %d y %d" % (len(b), same, len(tr), gm(tr), sum(d[i]["q2kn"]["estado"] == "SUCCESS" for i in d), sum(e[i]["q2kn"]["estado"] == "SUCCESS" for i in e if "q2kn" in e[i])))
