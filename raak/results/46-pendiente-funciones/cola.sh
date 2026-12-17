#!/usr/bin/env bash
# Barrido con tiempos de la regla de pendiente: las 215 instancias del articulo que alguna variante resuelve en 300 s
O=$HOME/ibex-local/results/pendiente-20261217; cd $O; mkdir -p e1
echo "$(date '+%F %T') inicio" >> cola.log
python3 $HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py opt e1/opt.csv 300 8 cfg-opt.txt $(cat lista-opt.txt | tr '\n' ' ') >> e1/opt.log 2>&1
echo "$(date '+%F %T') BARRIDO_PENDIENTE_LISTO" >> cola.log
