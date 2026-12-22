#!/usr/bin/env bash
# Instancias largas (no resueltas en 300 s) cuyas filas cambian con la regla de pendiente o con Q2_FLAT: 1800 s, P=8.
# e1: q2kn y q2pr sin opciones y con Q2_SLOPE=6, Q2_FLAT, Q2_PR_LIN. e2: E como referencia. Reanudable.
O=$HOME/ibex-local/results/largas-20261218; cd $O; mkdir -p e1 e2; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py
echo "$(date '+%F %T') inicio e1" >> cola.log
python3 $B opt e1/opt.csv 1800 ${P:-8} cfg-opt.txt $(cat lista.txt | tr '\n' ' ') >> e1/opt.log 2>&1
echo "$(date '+%F %T') E1_LISTO; inicio e2 (exact)" >> cola.log
python3 $B opt e2/opt.csv 1800 ${P:-8} cfg-exact.txt $(cat lista.txt | tr '\n' ' ') >> e2/opt.log 2>&1
echo "$(date '+%F %T') LARGAS_LISTO" >> cola.log
