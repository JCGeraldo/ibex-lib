#!/usr/bin/env bash
# Barrido largo de los cuatro cierres (q2, q2kn, q2pc, q2full), version rigurosa: 221 problemas a 1800 s y 17 sistemas
# a 900 s, semilla por omision (42), una sesion. Reanudable: relanzar con
#   cd ~/ibex-local/results/q2-largo-20261204 && setsid nohup bash cola.sh > /dev/null 2>&1 &
O=$HOME/ibex-local/results/q2-largo-20261204; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py; P=${P:-8}
cd $O; log() { echo "$(date '+%F %T') $*" >> cola.log; }
OPT=$(cat lista-opt.txt | tr '\n' ' '); CSP=$(cat lista-csp.txt | tr '\n' ' ')
log "INICIO P=$P"
mkdir -p e1
log "ETAPA 1 opt 1800 s"; python3 $B opt e1/opt.csv 1800 $P cfg-opt.txt $OPT >> e1/opt.log 2>&1
log "ETAPA 2 csp 900 s";  python3 $B csp e1/csp.csv 900 $P cfg-csp.txt $CSP >> e1/csp.log 2>&1
log "COLA_Q2LARGO_LISTA"
