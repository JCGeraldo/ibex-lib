#!/usr/bin/env bash
O=$HOME/ibex-local/results/ruido-q2pr-20261211; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py; P=${P:-8}
cd $O; log() { echo "$(date '+%F %T') $*" >> cola.log; }
log "INICIO P=$P"
python3 $B opt e1/opt.csv 120 $P cfg.txt $(cat lista.txt | tr '\n' ' ') >> e1/opt.log 2>&1
log "COLA_RUIDO_LISTA"
