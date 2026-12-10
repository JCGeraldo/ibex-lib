#!/usr/bin/env bash
O=$HOME/ibex-local/results/lineas-base-20261210; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py; P=${P:-8}
cd $O; log() { echo "$(date '+%F %T') $*" >> cola.log; }
log "INICIO P=$P"
log "ETAPA 1 synp 60 s";            python3 $B opt e1/opt.csv 60 $P cfg-synp.txt $(cat lista-synp.txt | tr '\n' ' ') >> e1/opt.log 2>&1
log "ETAPA 2 candidatas 300 s";     python3 $B opt e2/opt.csv 300 $P cfg-cand.txt $(cat lista-cand.txt | tr '\n' ' ') >> e2/opt.log 2>&1
log "ETAPA 3 221 problemas 60 s";   python3 $B opt e3/opt.csv 60 $P cfg-opt.txt $(cat lista-opt.txt | tr '\n' ' ') >> e3/opt.log 2>&1
log "COLA_BASE_LISTA"
