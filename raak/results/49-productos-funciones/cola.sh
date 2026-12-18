#!/usr/bin/env bash
# Opciones de productos y funciones en el solver: synt y synl (e1) y las 215 del articulo resolubles en 300 s (e2).
O=$HOME/ibex-local/results/productos-20261217; cd $O; mkdir -p e1 e2; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py
echo "$(date '+%F %T') inicio e1 (synt, synl)" >> cola.log
python3 $B opt e1/opt.csv 300 ${P:-6} cfg-opt.txt $(cat lista-syn.txt | tr '\n' ' ') >> e1/opt.log 2>&1
echo "$(date '+%F %T') E1_LISTO; inicio e2 (articulo)" >> cola.log
python3 $B opt e2/opt.csv 300 ${P:-6} cfg-opt.txt $(cat lista-art.txt | tr '\n' ' ') >> e2/opt.log 2>&1
echo "$(date '+%F %T') BARRIDO_PRODUCTOS_LISTO" >> cola.log
