#!/usr/bin/env python3
"""Como raak/q2/scripts/barrido_cfg.py en modo opt, pero cada variante fija tambien la relajacion lineal.
cfg: etiqueta  ejecutable  lr  aritmetica      (lr: xn | art | compo)
uso: barrido_lr.py salida.csv limite procesos cfg archivos..."""
import csv, os, re, shlex, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
out_csv, tlim, jobs, cfg_file, files = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5:]
configs = []
for line in open(cfg_file):
    p = shlex.split(line, comments=True)
    if p: configs.append((p[0], os.path.expanduser(p[1]), p[2], p[3]))
FIELDS = ["instancia", "conjunto", "config", "estado", "celdas", "f_lb", "f_ub", "cpu_s", "quad2"]
done = set()
if os.path.exists(out_csv): done = {(r["instancia"], r["config"]) for r in csv.DictReader(open(out_csv))}
else:
    with open(out_csv, "w", newline="") as fh: csv.DictWriter(fh, fieldnames=FIELDS).writeheader()
def run(task):
    f, (label, exe, lr, arith) = task
    r = {"instancia": Path(f).stem, "conjunto": Path(f).parent.name, "config": label}
    cmd = [exe, f, "--lr=" + lr] + (["--arith=" + arith] if lr != "xn" else []) + ["-t", str(tlim)]
    try: out = (lambda p: p.stdout + p.stderr)(subprocess.run(cmd, capture_output=True, text=True, timeout=tlim * 3 + 60))
    except subprocess.TimeoutExpired: out = "TIMEOUT-EXTERNO"
    r["estado"] = "SUCCESS" if "[passed]" in out and "time limit" not in out else ("TIME" if "time limit" in out else "ERROR")
    m = re.search(r"f\* in\s*\[([^,]+),([^\]]+)\]", out); r["f_lb"], r["f_ub"] = (m.group(1), m.group(2)) if m else ("", "")
    m = re.search(r"number of cells:\s*(\d+)", out); r["celdas"] = m.group(1) if m else ""
    m = re.search(r"cpu time used:\s*([0-9.eE+-]+)s", out); r["cpu_s"] = m.group(1) if m else ""
    m = re.search(r"QUAD2 stats: (.*)", out); r["quad2"] = m.group(1) if m else ""
    if r["estado"] == "ERROR" and "infeasible" in out.lower(): r["estado"] = "INFEASIBLE"
    if r["estado"] == "ERROR" and "unreached precision" in out: r["estado"] = "SIN_PRECISION"
    return r
tasks = [(f, c) for f in files for c in configs if (Path(f).stem, c[0]) not in done]
print(len(tasks), "corridas", flush=True)
with ThreadPoolExecutor(max_workers=jobs) as ex:
    for r in ex.map(run, tasks):
        with open(out_csv, "a", newline="") as fh: csv.DictWriter(fh, fieldnames=FIELDS).writerow(r)
        print(r["instancia"], r["config"], r["estado"], r["celdas"], r["cpu_s"], flush=True)
