#!/usr/bin/env bash
# Reuso de bloques dentro del solver. Encadenado: espera a que termine la tabla principal.
O=$HOME/ibex-local/results/reuso-bloques-20261216; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py; P=${P:-8}
PREV=$HOME/ibex-local/results/tabla-principal-20261216/cola.log
cd $O; log() { echo "$(date '+%F %T') $*" >> cola.log; }
log "EN ESPERA de la tabla principal"
until grep -q COLA_TABLA_LISTA $PREV; do sleep 30; done
log "INICIO P=$P"
python3 $B opt e1/opt.csv 60 $P cfg.txt $(cat lista.txt | tr '\n' ' ') >> e1/opt.log 2>&1
log "COLA_REUSO_LISTA"
