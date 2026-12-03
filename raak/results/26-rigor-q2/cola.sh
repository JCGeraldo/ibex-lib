#!/usr/bin/env bash
# Barrido de la version rigurosa de q2 frente a la sin modificar. Reanudable: relanzar con
#   cd ~/ibex-local/results/q2-rigor-20261202 && setsid nohup bash cola.sh > /dev/null 2>&1 &
O=$HOME/ibex-local/results/q2-rigor-20261202; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py; P=${P:-8}
cd $O; log() { echo "$(date '+%F %T') $*" >> cola.log; }
OPT=$(cat lista-opt.txt | tr '\n' ' '); CSP=$(cat lista-csp.txt | tr '\n' ' ')
log "INICIO P=$P"
mkdir -p e1 e2 e3
log "ETAPA 1 opt 30 s";  python3 $B opt e1/opt.csv 30 $P cfg-opt.txt $OPT > e1/opt.log 2>&1
log "ETAPA 1 csp 120 s"; python3 $B csp e1/csp.csv 120 $P cfg-csp.txt $CSP > e1/csp.log 2>&1
for s in 1 2 3 7; do log "ETAPA 2 semilla $s"; python3 $B opt e2/opt-s$s.csv 30 $P cfg-opt-s$s.txt $OPT > e2/opt-s$s.log 2>&1; done
log "ETAPA 3 opt 300 s"; python3 $B opt e3/opt.csv 300 $P cfg-opt.txt $OPT > e3/opt.log 2>&1
log "ETAPA 3 csp 900 s"; python3 $B csp e3/csp.csv 900 $P cfg-csp.txt $CSP > e3/csp.log 2>&1
log "COLA_Q2_LISTA"
