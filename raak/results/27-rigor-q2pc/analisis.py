"""Analisis de la comparacion del cierre por bloques producto: version rigurosa (rig) frente a sin modificar (ref).
uso: python3 analisis.py [carpeta de resultados]"""
import csv, collections, math, sys, os
O = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
def load(p): return list(csv.DictReader(open(os.path.join(O, p))))
def gm(v): return math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
FAM = lambda r: {"sinteticas": "synq", "sinteticas-log": "synl", "sinteticas-fun": "synt", "fqf": "fqf", "medium": "ibex", "hard": "ibex", "reales": "ibex"}.get(r["conjunto"], r["conjunto"])
def table(rows):
    d = collections.defaultdict(dict)
    for r in rows: d[r["instancia"]][r["config"]] = r
    return d
PAIRS = (("q2pc_ref", "q2pc_rig"), ("q2full_ref", "q2full_rig"))
CONFIGS = ("q2kn_rig", "q2pc_ref", "q2pc_rig", "q2full_ref", "q2full_rig")

d = table(load("e1/opt.csv")); print("===== Optimizacion, 30 s (%d instancias)" % len(d))
print("resueltas:", ", ".join("%s %d" % (c, sum(d[i][c]["estado"] == "SUCCESS" for i in d)) for c in CONFIGS))
print("con ERROR:", sorted(i for i in d if any(r["estado"] == "ERROR" for r in d[i].values())))
inc = []
for i, cs in d.items():
    ok = [r for r in cs.values() if r["estado"] == "SUCCESS" and r["f_lb"] and r["f_ub"]]
    if len(ok) < 2: continue
    lb = max(float(r["f_lb"]) for r in ok); ub = min(float(r["f_ub"]) for r in ok)
    if lb > ub + 1e-6 * max(1.0, abs(ub)) + 2e-7: inc.append((i, lb, ub))
print("inconsistencias de optimo entre las cinco configuraciones:", len(inc), inc[:10])
def compare(a, b, label=True):
    both = [i for i in d if d[i][a]["estado"] == "SUCCESS" and d[i][b]["estado"] == "SUCCESS"]
    onlya = sorted(i for i in d if d[i][a]["estado"] == "SUCCESS" and d[i][b]["estado"] != "SUCCESS")
    onlyb = sorted(i for i in d if d[i][b]["estado"] == "SUCCESS" and d[i][a]["estado"] != "SUCCESS")
    same = sum(d[i][a]["celdas"] == d[i][b]["celdas"] for i in both)
    print("%s / %s: ambas %d, mismas celdas %d, solo %s %s, solo %s %s" % (b, a, len(both), same, a, onlya, b, onlyb))
    byf = collections.defaultdict(list)
    for i in both:
        x = (i, max(int(d[i][a]["celdas"]), 1), max(int(d[i][b]["celdas"]), 1), max(float(d[i][a]["cpu_s"]), 1e-4), max(float(d[i][b]["cpu_s"]), 1e-4))
        byf[FAM(d[i][a])].append(x); byf["TODAS"].append(x)
    for f in sorted(byf):
        v = byf[f]; big = [x for x in v if x[3] >= 1.0 and x[4] >= 1.0]; cr = [x[2] / x[1] for x in v]
        line = "   %-6s n=%3d celdas %.3f (min %.2f max %.2f) tiempo %.3f" % (f, len(v), gm(cr), min(cr), max(cr), gm([x[4] / x[3] for x in v]))
        if big: line += " | >=1 s: n=%d celdas %.3f tiempo %.3f tiempo/celda %.3f" % (len(big), gm([x[2] / x[1] for x in big]), gm([x[4] / x[3] for x in big]), gm([(x[4] / x[2]) / (x[3] / x[1]) for x in big]))
        print(line)
    worst = sorted(byf["TODAS"], key=lambda x: abs(math.log(x[2] / x[1])), reverse=True)[:6]
    print("   mayores diferencias de celdas:", [(x[0], x[1], x[2]) for x in worst])
for a, b in PAIRS: compare(a, b)
print("\n===== Entre cierres (version rigurosa)")
compare("q2kn_rig", "q2pc_rig"); compare("q2kn_rig", "q2full_rig"); compare("q2pc_rig", "q2full_rig")

d = table(load("e1/csp.csv")); print("\n===== Sistemas, 120 s (%d)" % len(d))
for a, b in PAIRS:
    st = sum(d[i][a]["estado"] == d[i][b]["estado"] for i in d)
    fin = [i for i in d if d[i][a]["estado"] not in ("TIME_OUT", "ERROR") and d[i][b]["estado"] not in ("TIME_OUT", "ERROR")]
    sol = sum(d[i][a]["solution"] == d[i][b]["solution"] and d[i][a]["boundary"] == d[i][b]["boundary"] and d[i][a]["unknown"] == d[i][b]["unknown"] for i in fin)
    cr = [int(d[i][b]["celdas"]) / int(d[i][a]["celdas"]) for i in fin if int(d[i][a]["celdas"]) > 0]
    big = [i for i in fin if float(d[i][a]["tiempo"]) >= 1 and int(d[i][a]["celdas"]) > 0]
    tc = [(float(d[i][b]["tiempo"]) / int(d[i][b]["celdas"])) / (float(d[i][a]["tiempo"]) / int(d[i][a]["celdas"])) for i in big]
    print("  %s / %s: mismo estado %d/%d; terminan ambas %d, mismas soluciones %d; celdas %.4f (min %.3f max %.3f); tiempo/celda (>=1 s, n=%d) %.3f" % (b, a, st, len(d), len(fin), sol, gm(cr), min(cr), max(cr), len(tc), gm(tc)))
for i in sorted(d): print("     %-14s" % i, " ".join("%s:%s/%s/%s" % (c, d[i][c]["estado"][:4], d[i][c]["celdas"], d[i][c]["solution"]) for c in CONFIGS))
