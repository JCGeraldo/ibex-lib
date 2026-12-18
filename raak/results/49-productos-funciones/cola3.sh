#!/usr/bin/env bash
# Instancias cuyas filas cambian con las opciones y que no estan en la lista de 215 (largas o excluidas): 180 s, P=6.
O=$HOME/ibex-local/results/productos-20261217; cd $O; mkdir -p e3; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py
echo "$(date '+%F %T') inicio e3 (fuera de la lista)" >> cola.log
python3 $B opt e3/opt.csv 180 ${P:-6} cfg-fuera.txt $(cat lista-fuera.txt | tr '\n' ' ') >> e3/opt.log 2>&1
echo "$(date '+%F %T') E3_LISTO" >> cola.log
