"""Analisis del barrido rigor q2: version rigurosa (rig) frente a sin modificar (ref), y frente a af2 y sh.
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

def opt_report(name, rows, pairs=(("q2_ref", "q2_rig"), ("q2kn_ref", "q2kn_rig"))):
    d = table(rows); print("\n=====", name, "(%d instancias)" % len(d))
    err = sorted(i for i in d if any(r["estado"] == "ERROR" for r in d[i].values()))
    print("con ERROR:", err)
    # consistencia de optimos entre todas las configuraciones que terminan
    inc = []
    for i, cs in d.items():
        ok = [r for r in cs.values() if r["estado"] == "SUCCESS" and r["f_lb"] and r["f_ub"]]
        if len(ok) < 2: continue
        lb = max(float(r["f_lb"]) for r in ok); ub = min(float(r["f_ub"]) for r in ok)
        tol = 1e-6 * max(1.0, abs(ub)) + 2e-7
        if lb > ub + tol: inc.append((i, lb, ub, [(r["config"], r["f_lb"], r["f_ub"]) for r in ok]))
    print("inconsistencias de optimo (mayor cota inferior > menor cota superior + tolerancia):", len(inc))
    for x in inc[:10]: print("   ", x)
    for a, b in pairs:
        both = [i for i in d if a in d[i] and b in d[i] and d[i][a]["estado"] == "SUCCESS" and d[i][b]["estado"] == "SUCCESS"]
        onlya = sorted(i for i in d if a in d[i] and b in d[i] and d[i][a]["estado"] == "SUCCESS" and d[i][b]["estado"] != "SUCCESS")
        onlyb = sorted(i for i in d if a in d[i] and b in d[i] and d[i][b]["estado"] == "SUCCESS" and d[i][a]["estado"] != "SUCCESS")
        same = sum(d[i][a]["celdas"] == d[i][b]["celdas"] for i in both)
        print("%s vs %s: ambas %d, mismas celdas %d, solo %s %s, solo %s %s" % (a, b, len(both), same, a, onlya, b, onlyb))
        byf = collections.defaultdict(list)
        for i in both:
            ca, cb = max(int(d[i][a]["celdas"]), 1), max(int(d[i][b]["celdas"]), 1); ta, tb = float(d[i][a]["cpu_s"]), float(d[i][b]["cpu_s"])
            byf[FAM(d[i][a])].append((i, ca, cb, ta, tb)); byf["TODAS"].append((i, ca, cb, ta, tb))
        for f in sorted(byf):
            v = byf[f]; big = [x for x in v if x[3] >= 1.0 and x[4] >= 1.0]
            cr = [x[2] / x[1] for x in v]
            line = "   %-6s n=%3d celdas %s/%s %.3f (min %.2f max %.2f)" % (f, len(v), b, a, gm(cr), min(cr), max(cr))
            if big: line += " | >=1 s: n=%d celdas %.3f tiempo %.3f tiempo/celda %.3f" % (len(big), gm([x[2] / x[1] for x in big]), gm([x[4] / x[3] for x in big]), gm([(x[4] / x[2]) / (x[3] / x[1]) for x in big]))
            print(line)
        worst = sorted(byf["TODAS"], key=lambda x: abs(math.log(x[2] / x[1])), reverse=True)[:6]
        print("   mayores diferencias de celdas:", [(x[0], x[1], x[2]) for x in worst])
    return d

def versus(name, rows, a, b):
    d = table(rows)
    both = [i for i in d if d[i][a]["estado"] == "SUCCESS" and d[i][b]["estado"] == "SUCCESS"]
    byf = collections.defaultdict(list)
    for i in both:
        x = (max(int(d[i][b]["celdas"]), 1) / max(int(d[i][a]["celdas"]), 1), max(float(d[i][b]["cpu_s"]), 1e-4) / max(float(d[i][a]["cpu_s"]), 1e-4), float(d[i][a]["cpu_s"]))
        byf[FAM(d[i][a])].append(x); byf["TODAS"].append(x)
    sa = sum(d[i][a]["estado"] == "SUCCESS" for i in d); sb = sum(d[i][b]["estado"] == "SUCCESS" for i in d)
    print("%s: %s/%s resueltas %d/%d;" % (name, b, a, sb, sa), "; ".join("%s n=%d celdas %.3f tiempo %.3f" % (f, len(v), gm([x[0] for x in v]), gm([x[1] for x in v])) for f, v in sorted(byf.items())))

e1 = load("e1/opt.csv"); e3 = load("e3/opt.csv")
opt_report("ETAPA 1, optimizacion 30 s", e1)
opt_report("ETAPA 3, optimizacion 300 s", e3)
print("\n===== Frente a af2 y sh (resueltas por ambas)")
for nm, rows in (("30 s", e1), ("300 s", e3)):
    for b in ("sh", "q2_rig", "q2kn_rig"): versus(nm, rows, "af2", b)
    versus(nm, rows, "sh", "q2kn_rig"); versus(nm, rows, "q2_rig", "q2kn_rig")

print("\n===== ETAPA 2, semillas (30 s): cociente de celdas rig/ref por semilla, instancias resueltas por ambas")
allr = collections.defaultdict(lambda: collections.defaultdict(dict))
for s in ("1", "2", "3", "7"):
    d = table(load("e2/opt-s%s.csv" % s))
    for a, b in (("q2_ref", "q2_rig"), ("q2kn_ref", "q2kn_rig")):
        both = [i for i in d if d[i][a]["estado"] == "SUCCESS" and d[i][b]["estado"] == "SUCCESS"]
        cr = [max(int(d[i][b]["celdas"]), 1) / max(int(d[i][a]["celdas"]), 1) for i in both]
        for i in both: allr[a][i][s] = (max(int(d[i][a]["celdas"]), 1), max(int(d[i][b]["celdas"]), 1))
        st = [(i, d[i][a]["estado"], d[i][b]["estado"]) for i in d if (d[i][a]["estado"] == "SUCCESS") != (d[i][b]["estado"] == "SUCCESS")]
        print("  semilla %s %s: n=%d media geom %.4f, iguales %d, estado distinto %s" % (s, b, len(cr), gm(cr), sum(c == 1 for c in cr), st))
d1 = table(e1)
for a, b in (("q2_ref", "q2_rig"), ("q2kn_ref", "q2kn_rig")):
    # ruido: dispersion entre semillas de la MISMA version frente a diferencia entre versiones
    noisy = []
    for i, ss in allr[a].items():
        if len(ss) < 4: continue
        ra = [v[0] for v in ss.values()]; rb = [v[1] for v in ss.values()]
        spread = max(ra) / min(ra); diff = gm(rb) / gm(ra)
        noisy.append((i, spread, diff))
    cambia = [x for x in noisy if abs(math.log(x[2])) > math.log(1.05)]
    print("  %s: %d instancias con 4 semillas; media geom (sobre semillas e instancias) rig/ref %.4f; con diferencia media > 5 %%: %d" % (b, len(noisy), gm([x[2] for x in noisy]), len(cambia)))
    for x in sorted(cambia, key=lambda x: -abs(math.log(x[2])))[:8]: print("      %-34s dispersion entre semillas (ref) %.2f  rig/ref %.3f" % x)

print("\n===== Sistemas (CSP)")
for nm, p in (("120 s", "e1/csp.csv"), ("900 s", "e3/csp.csv")):
    d = table(load(p)); print(nm)
    for a, b in (("q2_ref", "q2_rig"), ("q2kn_ref", "q2kn_rig")):
        st = sum(d[i][a]["estado"] == d[i][b]["estado"] for i in d)
        fin = [i for i in d if d[i][a]["estado"] not in ("TIME_OUT", "ERROR") and d[i][b]["estado"] not in ("TIME_OUT", "ERROR")]
        sol = sum(d[i][a]["solution"] == d[i][b]["solution"] and d[i][a]["boundary"] == d[i][b]["boundary"] and d[i][a]["unknown"] == d[i][b]["unknown"] for i in fin)
        cr = [int(d[i][b]["celdas"]) / int(d[i][a]["celdas"]) for i in fin if int(d[i][a]["celdas"]) > 0]
        big = [i for i in fin if float(d[i][a]["tiempo"]) >= 1 and int(d[i][a]["celdas"]) > 0]
        tc = [(float(d[i][b]["tiempo"]) / int(d[i][b]["celdas"])) / (float(d[i][a]["tiempo"]) / int(d[i][a]["celdas"])) for i in big]
        print("  %s vs %s: mismo estado %d/%d; terminan ambas %d, mismas soluciones %d; celdas %.4f (min %.3f max %.3f); tiempo/celda (>=1 s, n=%d) %.3f" % (a, b, st, len(d), len(fin), sol, gm(cr), min(cr), max(cr), len(tc), gm(tc)))
    for i in sorted(d): print("     %-14s" % i, " ".join("%s:%s/%s/%s" % (c, d[i][c]["estado"][:4], d[i][c]["celdas"], d[i][c]["solution"]) for c in ("af2", "sh", "q2_ref", "q2_rig", "q2kn_ref", "q2kn_rig")))
