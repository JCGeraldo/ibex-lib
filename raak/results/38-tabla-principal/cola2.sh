#!/usr/bin/env bash
# Repeticion de synt y synl de la tabla principal con la maquina libre (mismo binario y configuracion).
O=$HOME/ibex-local/results/tabla-principal-20261216; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py; P=${P:-8}
cd $O; log() { echo "$(date '+%F %T') $*" >> cola.log; }
log "INICIO repeticion de synt y synl, P=$P"
python3 $B opt e2/opt.csv 1800 $P cfg-opt.txt $(cat lista-noche.txt | tr '\n' ' ') >> e2/opt.log 2>&1
log "COLA_NOCHE_LISTA"
