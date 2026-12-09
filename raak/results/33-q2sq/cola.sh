#!/usr/bin/env bash
O=$HOME/ibex-local/results/q2sq-20261209; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py; P=${P:-8}
cd $O; log() { echo "$(date '+%F %T') $*" >> cola.log; }
OPT=$(cat lista-opt.txt | tr '\n' ' ')
log "INICIO P=$P"
python3 $B opt e1/opt.csv 60 $P cfg-opt.txt $OPT >> e1/opt.log 2>&1
log "COLA_Q2SQ_LISTA"
