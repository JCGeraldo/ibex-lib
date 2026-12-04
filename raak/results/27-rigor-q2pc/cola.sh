#!/usr/bin/env bash
# Version rigurosa del cierre por bloques producto (q2pc, q2full) frente a la sin modificar. Reanudable: relanzar con
#   cd ~/ibex-local/results/q2pc-rigor-20261203 && setsid nohup bash cola.sh > /dev/null 2>&1 &
O=$HOME/ibex-local/results/q2pc-rigor-20261203; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py; P=${P:-8}
cd $O; log() { echo "$(date '+%F %T') $*" >> cola.log; }
OPT=$(cat lista-opt.txt | tr '\n' ' '); CSP=$(cat lista-csp.txt | tr '\n' ' ')
log "INICIO P=$P"
mkdir -p e1
log "ETAPA 1 opt 30 s";  python3 $B opt e1/opt.csv 30 $P cfg-opt.txt $OPT > e1/opt.log 2>&1
log "ETAPA 1 csp 120 s"; python3 $B csp e1/csp.csv 120 $P cfg-csp.txt $CSP > e1/csp.log 2>&1
log "COLA_Q2PC_LISTA"
