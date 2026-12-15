#!/usr/bin/env bash
O=$HOME/ibex-local/results/simbolo-cuadrado-20261215; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py; P=${P:-8}
cd $O; log() { echo "$(date '+%F %T') $*" >> cola.log; }
log "INICIO P=$P"
log "ETAPA 1 221 problemas 60 s";  python3 $B opt e1/opt.csv 60 $P cfg-opt.txt $(cat lista-opt.txt | tr '\n' ' ') >> e1/opt.log 2>&1
log "ETAPA 2 largas 400 s";        python3 $B opt e2/opt.csv 400 $P cfg-opt.txt $(cat lista-largas.txt | tr '\n' ' ') >> e2/opt.log 2>&1
log "COLA_SIMBOLO_LISTA"
