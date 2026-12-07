"""Barrido largo de los cuatro cierres (version rigurosa): 221 problemas a 1800 s y 17 sistemas a 900 s.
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
CONFIGS = ("q2", "q2kn", "q2pc", "q2full")

d = table(load("e1/opt.csv")); d = {i: c for i, c in d.items() if all(k in c for k in CONFIGS)}
print("===== Optimizacion, 1800 s (%d instancias completas)" % len(d))
fam = {i: FAM(d[i]["q2"]) for i in d}; fams = sorted(set(fam.values()))
print("resueltas por familia (%s):" % ", ".join("%s %d" % (f, sum(v == f for v in fam.values())) for f in fams))
for c in CONFIGS:
    print("   %-7s total %3d | %s" % (c, sum(d[i][c]["estado"] == "SUCCESS" for i in d), "  ".join("%s %d" % (f, sum(d[i][c]["estado"] == "SUCCESS" for i in d if fam[i] == f)) for f in fams)))
print("otros estados:", {c: dict(collections.Counter(d[i][c]["estado"] for i in d if d[i][c]["estado"] != "SUCCESS")) for c in CONFIGS})
print("con ERROR:", sorted(i for i in d if any(r["estado"] == "ERROR" for r in d[i].values())))
print("resueltas por las cuatro:", sum(all(d[i][c]["estado"] == "SUCCESS" for c in CONFIGS) for i in d), "| por ninguna:", sum(all(d[i][c]["estado"] != "SUCCESS" for c in CONFIGS) for i in d))
inc = []
for i, cs in d.items():
    ok = [r for r in cs.values() if r["estado"] == "SUCCESS" and r["f_lb"] and r["f_ub"]]
    if len(ok) < 2: continue
    lb = max(float(r["f_lb"]) for r in ok); ub = min(float(r["f_ub"]) for r in ok)
    if lb > ub + 1e-6 * max(1.0, abs(ub)) + 2e-7: inc.append((i, lb, ub))
print("inconsistencias de optimo:", len(inc), inc[:10])
# cotas de las que no terminan: f_lb mayor es mejor
print("CPU total (h):", {c: round(sum(float(d[i][c]["cpu_s"] or 0) for i in d) / 3600, 1) for c in CONFIGS})
def compare(a, b):
    both = [i for i in d if d[i][a]["estado"] == "SUCCESS" and d[i][b]["estado"] == "SUCCESS"]
    onlya = sorted(i for i in d if d[i][a]["estado"] == "SUCCESS" and d[i][b]["estado"] != "SUCCESS")
    onlyb = sorted(i for i in d if d[i][b]["estado"] == "SUCCESS" and d[i][a]["estado"] != "SUCCESS")
    print("\n%s / %s: ambas %d; solo %s (%d) %s; solo %s (%d) %s" % (b, a, len(both), a, len(onlya), onlya, b, len(onlyb), onlyb))
    byf = collections.defaultdict(list)
    for i in both:
        x = (i, max(int(d[i][a]["celdas"]), 1), max(int(d[i][b]["celdas"]), 1), max(float(d[i][a]["cpu_s"]), 1e-4), max(float(d[i][b]["cpu_s"]), 1e-4))
        byf[fam[i]].append(x); byf["TODAS"].append(x)
    for f in sorted(byf):
        v = byf[f]; big = [x for x in v if x[3] >= 1.0 and x[4] >= 1.0]; cr = [x[2] / x[1] for x in v]
        line = "   %-6s n=%3d celdas %.3f (min %.2f max %.2f) tiempo %.3f" % (f, len(v), gm(cr), min(cr), max(cr), gm([x[4] / x[3] for x in v]))
        if big: line += " | >=1 s: n=%d celdas %.3f tiempo %.3f tiempo/celda %.3f" % (len(big), gm([x[2] / x[1] for x in big]), gm([x[4] / x[3] for x in big]), gm([(x[4] / x[2]) / (x[3] / x[1]) for x in big]))
        hard = [x for x in v if max(x[3], x[4]) >= 30.0]
        if hard: line += " | >=30 s: n=%d celdas %.3f tiempo %.3f" % (len(hard), gm([x[2] / x[1] for x in hard]), gm([x[4] / x[3] for x in hard]))
        print(line)
    # en las que ninguna de las dos termina: quien deja mejor cota inferior
    none = [i for i in d if d[i][a]["estado"] == "TIME" and d[i][b]["estado"] == "TIME" and d[i][a]["f_lb"] and d[i][b]["f_lb"]]
    if none:
        wa = sum(float(d[i][a]["f_lb"]) > float(d[i][b]["f_lb"]) + 1e-9 for i in none); wb = sum(float(d[i][b]["f_lb"]) > float(d[i][a]["f_lb"]) + 1e-9 for i in none)
        print("   ninguna termina: %d; mejor cota inferior %s %d, %s %d" % (len(none), a, wa, b, wb))
for a, b in (("q2", "q2kn"), ("q2kn", "q2pc"), ("q2kn", "q2full"), ("q2pc", "q2full"), ("q2", "q2pc")): compare(a, b)
# resueltas en funcion del limite
print("\nresueltas dentro de T segundos de CPU:")
for T in (30, 300, 900, 1800):
    print("   T=%4d  " % T + "  ".join("%s %d" % (c, sum(d[i][c]["estado"] == "SUCCESS" and float(d[i][c]["cpu_s"]) <= T for i in d)) for c in CONFIGS))

if os.path.exists(os.path.join(O, "e1/csp.csv")):
    d = table(load("e1/csp.csv")); d = {i: c for i, c in d.items() if all(k in c for k in CONFIGS)}
    print("\n===== Sistemas, 900 s (%d)" % len(d))
    for i in sorted(d): print("   %-14s" % i, "  ".join("%s:%s/%s celdas/%s sol/%s s" % (c, d[i][c]["estado"][:5], d[i][c]["celdas"], d[i][c]["solution"], d[i][c]["tiempo"][:7]) for c in CONFIGS))
    for a, b in (("q2", "q2kn"), ("q2kn", "q2pc"), ("q2kn", "q2full")):
        fin = [i for i in d if d[i][a]["estado"] not in ("TIME_OUT", "ERROR") and d[i][b]["estado"] not in ("TIME_OUT", "ERROR") and int(d[i][a]["celdas"] or 0) > 0 and int(d[i][b]["celdas"] or 0) > 0]
        cr = [int(d[i][b]["celdas"]) / int(d[i][a]["celdas"]) for i in fin]; tr = [max(float(d[i][b]["tiempo"]), 1e-3) / max(float(d[i][a]["tiempo"]), 1e-3) for i in fin]
        sol = sum(d[i][a]["solution"] == d[i][b]["solution"] for i in fin)
        print("   %s / %s: terminan ambas %d, mismas soluciones %d, celdas %.3f, tiempo %.3f" % (b, a, len(fin), sol, gm(cr), gm(tr)))
