"""sh, q2kn, q2sq, q2pr y q2pc a 60 s en una sesion (221 problemas), y cuatro instancias largas a 400 s.
uso: python3 analisis.py [carpeta] [csv de 34-lineas-base/e3]"""
import csv, collections, math, sys, os
O = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
def load(p): return list(csv.DictReader(open(p)))
def gm(v): return math.exp(sum(map(math.log, v)) / len(v)) if v else float('nan')
FAM = lambda r: {"sinteticas": "synq", "sinteticas-log": "synl", "sinteticas-fun": "synt", "fqf": "fqf", "medium": "ibex", "hard": "ibex", "reales": "ibex"}.get(r["conjunto"], r["conjunto"])
def table(rows):
    d = collections.defaultdict(dict)
    for r in rows: d[r["instancia"]][r["config"]] = r
    return d
CONFIGS = ("sh", "q2kn", "q2sq", "q2pr", "q2pc")
d = table(load(os.path.join(O, "e1/opt.csv"))); d = {i: c for i, c in d.items() if all(k in c for k in CONFIGS)}
print("===== Optimizacion, 60 s (%d instancias completas)" % len(d))
fam = {i: FAM(d[i]["sh"]) for i in d}; fams = sorted(set(fam.values()))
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
for T in (10, 30, 60): print("   T=%4d  " % T + "  ".join("%s %d" % (c, sum(d[i][c]["estado"] == "SUCCESS" and float(d[i][c]["cpu_s"]) <= T for i in d)) for c in CONFIGS))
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
compare("q2kn", "q2pr"); compare("q2sq", "q2pr"); compare("q2pc", "q2pr"); compare("sh", "q2pr"); compare("sh", "q2kn")
allc = {i for i in d if all(d[i][c]["estado"] == "SUCCESS" for c in CONFIGS)}
print("\n--- sobre las %d que resuelven las cinco" % len(allc))
for a, b in (("q2kn", "q2pr"), ("q2pc", "q2pr"), ("sh", "q2pr"), ("sh", "q2kn"), ("sh", "q2pc")): compare(a, b, allc, "(cinco)")
ch = sorted((int(d[i]["q2pr"]["celdas"]) / max(int(d[i]["q2kn"]["celdas"]), 1), i, int(d[i]["q2kn"]["celdas"]), int(d[i]["q2sq"]["celdas"]), int(d[i]["q2pr"]["celdas"]), int(d[i]["q2pc"]["celdas"]), int(d[i]["sh"]["celdas"]) if d[i]["sh"]["estado"] == "SUCCESS" else -1)
            for i in d if all(d[i][c]["estado"] == "SUCCESS" for c in ("q2kn", "q2sq", "q2pr", "q2pc")) and d[i]["q2pr"]["celdas"] != d[i]["q2kn"]["celdas"])
n4 = sum(all(d[i][c]["estado"] == "SUCCESS" for c in ("q2kn", "q2sq", "q2pr", "q2pc")) for i in d)
print("\nq2pr cambia las celdas de q2kn en %d de %d (resueltas por los cuatro cierres); baja en %d, sube en %d" % (len(ch), n4, sum(x[0] < 1 for x in ch), sum(x[0] > 1 for x in ch)))
print("por familia:", dict(collections.Counter(fam[x[1]] for x in ch)))
for f in sorted(set(fam.values())):
    v = [x for x in ch if fam[x[1]] == f]
    if v: print("   %-5s n=%3d  q2pr/q2kn celdas %.3f (baja %d, sube %d)" % (f, len(v), gm([x[0] for x in v]), sum(x[0] < 1 for x in v), sum(x[0] > 1 for x in v)))
print("   las 12 que mas bajan y las 8 que mas suben: instancia, celdas q2kn, q2sq, q2pr, q2pc, sh")
for x in ch[:12] + ch[-8:]: print("   %-30s %9d %9d %9d %9d %9d  (%.3f)" % (x[1], x[2], x[3], x[4], x[5], x[6], x[0]))
if len(sys.argv) > 2:
    e = table(load(sys.argv[2]))
    for c in ("sh", "q2kn"):
        b = [i for i in d if i in e and c in e[i] and d[i][c]["estado"] == "SUCCESS" and e[i][c]["estado"] == "SUCCESS"]
        dif = [(i, e[i][c]["celdas"], d[i][c]["celdas"]) for i in b if e[i][c]["celdas"] != d[i][c]["celdas"]]
        print("\n%s frente a 34-lineas-base: %d comunes resueltas, celdas distintas en %d %s" % (c, len(b), len(dif), dif[:6]))
# ---- e2: instancias largas
p2 = os.path.join(O, "e2/opt.csv")
if os.path.exists(p2):
    e = table(load(p2))
    print("\n===== e2: instancias largas, 400 s (celdas y segundos)")
    print("%-10s" % "" + "".join("%20s" % c for c in CONFIGS))
    for i in sorted(e): print("%-10s" % i + "".join("%20s" % ("%9s %7.1fs" % (e[i][c]["celdas"], float(e[i][c]["cpu_s"] or 0)) if e[i][c]["estado"] == "SUCCESS" else e[i][c]["estado"]) for c in CONFIGS))
