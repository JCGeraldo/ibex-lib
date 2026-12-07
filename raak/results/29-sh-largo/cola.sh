#!/usr/bin/env bash
# af2 y sh a 1800 s con q2kn en la misma sesion (tabla principal frente a sh). Encadenado: espera a que termine el
# barrido largo de los cuatro cierres (q2-largo-20261204). Reanudable: relanzar con
#   cd ~/ibex-local/results/q2-sh-largo-20261204 && setsid nohup bash cola.sh > /dev/null 2>&1 &
O=$HOME/ibex-local/results/q2-sh-largo-20261204; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py; P=${P:-8}
PREV=$HOME/ibex-local/results/q2-largo-20261204/cola.log
cd $O; log() { echo "$(date '+%F %T') $*" >> cola.log; }
log "EN ESPERA del barrido de los cuatro cierres"
until command grep -q COLA_Q2LARGO_LISTA $PREV; do sleep 60; done
OPT=$(cat lista-opt.txt | tr '\n' ' ')
log "INICIO P=$P"
mkdir -p e1
log "ETAPA 1 opt 1800 s (af2, sh, q2kn)"; python3 $B opt e1/opt.csv 1800 $P cfg-opt.txt $OPT >> e1/opt.log 2>&1
log "COLA_SH_LISTA"
