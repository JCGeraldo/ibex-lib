"""Barrido con varias configuraciones (binario, aritmetica, opciones), en paralelo y reanudable.

Uso: python3 barrido_cfg.py opt|csp <salida.csv> <tiempo_limite_s> <trabajos> <configs.txt> <bch>...

configs.txt: una configuracion por linea,  etiqueta  ejecutable  aritmetica  [opciones extra...]
  opt  corre  <ejecutable> <bch> --lr=art --arith=<aritmetica> -t <T> [extra]             (ibexopt-raak)
  csp  corre  <ejecutable> <bch> --ctc=default-xn+affine --arith=<aritmetica> -t <T> -q [extra]   (ibexsolve-raak)
Las corridas se ordenan por instancia y, dentro de ella, por configuracion: las configuraciones de una misma
instancia corren casi al mismo tiempo, que es lo que pide comparar sus tiempos. Una fila por (instancia,
etiqueta); omite las que ya estan en el CSV. Generaliza barrido_opt.py y barrido_solve.py (mismos campos).
"""
import csv, os, re, shlex, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

mode, out_csv, tlim, jobs, cfg_file, files = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6:]
assert mode in ("opt", "csp")
configs = []
for line in open(cfg_file):
    p = shlex.split(line, comments=True)
    if p: configs.append((p[0], os.path.expanduser(p[1]), p[2], p[3:]))
COMMON = ["instancia", "conjunto", "config", "estado", "celdas"]
FIELDS = COMMON + (["f_lb", "f_ub", "cpu_s", "quad2"] if mode == "opt" else
                   ["tiempo", "solution", "boundary", "unknown", "pending", "q2_evals", "q2_failed", "q2_unsupported"])
done = set()
if os.path.exists(out_csv):
    done = {(r["instancia"], r["config"]) for r in csv.DictReader(open(out_csv))}
else:
    with open(out_csv, "w", newline="") as fh: csv.DictWriter(fh, fieldnames=FIELDS).writeheader()

def run(task):
    f, (label, exe, arith, extra) = task
    r = {"instancia": Path(f).stem, "conjunto": Path(f).parent.name, "config": label}
    base = ["--lr=art"] if mode == "opt" else ["--ctc=default-xn+affine"]
    cmd = [exe, f] + base + [f"--arith={arith}", "-t", str(tlim)] + (["-q"] if mode == "csp" else []) + extra
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=tlim * 3 + 60)
        out = p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        out = "TIMEOUT-EXTERNO"
    if mode == "opt":
        r["estado"] = "SUCCESS" if "[passed]" in out and "time limit" not in out else ("TIME" if "time limit" in out else "ERROR")
        m = re.search(r"f\* in\s*\[([^,]+),([^\]]+)\]", out); r["f_lb"], r["f_ub"] = (m.group(1), m.group(2)) if m else ("", "")
        m = re.search(r"number of cells:\s*(\d+)", out); r["celdas"] = m.group(1) if m else ""
        m = re.search(r"cpu time used:\s*([0-9.eE+-]+)s", out); r["cpu_s"] = m.group(1) if m else ""
        m = re.search(r"QUAD2 stats: (.*)", out); r["quad2"] = m.group(1) if m else ""
        if r["estado"] == "ERROR" and "infeasible" in out.lower(): r["estado"] = "INFEASIBLE"
    else:
        m = re.search(r"RAAK-SOLVE (.*)", out)
        kv = dict(re.findall(r"(\w+)=(\S+)", m.group(1))) if m else {"status": "ERROR"}
        r.update({"estado": kv.get("status"), "celdas": kv.get("cells", ""), "tiempo": kv.get("time", "")})
        for k in ("solution", "boundary", "unknown", "pending", "q2_evals", "q2_failed", "q2_unsupported"): r[k] = kv.get(k, "")
    return r

tasks = [(f, c) for f in files for c in configs if (Path(f).stem, c[0]) not in done]
print(len(tasks), "corridas", flush=True)
with ThreadPoolExecutor(max_workers=jobs) as ex:
    for r in ex.map(run, tasks):
        with open(out_csv, "a", newline="") as fh: csv.DictWriter(fh, fieldnames=FIELDS).writerow(r)
        print(r["instancia"], r["config"], r["estado"], r["celdas"], r.get("cpu_s", r.get("tiempo", "")), flush=True)
