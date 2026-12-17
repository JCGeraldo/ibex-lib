#!/usr/bin/env bash
# Etapas 3 a 5 de la noche, encadenadas detras de cola.sh. Se detienen a las 10:00 si no terminaron (vigia3.sh).
#   3: QCP5 de la biblioteca de A. Lambert (30 instancias de 10 a 30 variables), 300 s
#   4: IbexOpt por omision (xn) y relajacion combinada (compo) frente a q2kn, 221 problemas, 120 s
#   5: 6 instancias chicas de QPLIB, 300 s (exploratorio)
O=$HOME/ibex-local/results/noche-20261216; P=${P:-8}
cd $O; log() { echo "$(date '+%F %T') $*" >> cola.log; }
until grep -q COLA_NOCHE2_LISTA cola.log; do sleep 30; done
log "ETAPA 3 QCP5, 300 s";                python3 barrido_lr.py e3/opt.csv 300 $P cfg-qcp.txt $(cat lista-qcp.txt | tr '\n' ' ') >> e3/opt.log 2>&1
log "ETAPA 4 relajaciones, 120 s";        python3 barrido_lr.py e4/opt.csv 120 $P cfg-lr.txt $(cat lista-opt.txt | tr '\n' ' ') >> e4/opt.log 2>&1
log "ETAPA 5 QPLIB chicas, 300 s";        python3 barrido_lr.py e5/opt.csv 300 $P cfg-qcp.txt $(cat lista-qplib.txt | tr '\n' ' ') >> e5/opt.log 2>&1
log "COLA_NOCHE3_LISTA"
