#!/usr/bin/env bash
# Tabla principal: S+, SH, E, q2kn y q2pr a 1800 s. Reanudable: relanzar con
#   cd ~/ibex-local/results/tabla-principal-20261216 && setsid nohup bash cola.sh > /dev/null 2>&1 &
O=$HOME/ibex-local/results/tabla-principal-20261216; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py; P=${P:-8}
cd $O; log() { echo "$(date '+%F %T') $*" >> cola.log; }
log "INICIO P=$P"
python3 $B opt e1/opt.csv 1800 $P cfg-opt.txt $(cat lista-opt.txt | tr '\n' ' ') >> e1/opt.log 2>&1
log "COLA_TABLA_LISTA"
