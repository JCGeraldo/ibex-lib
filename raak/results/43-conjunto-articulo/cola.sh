#!/usr/bin/env bash
# Cola de la noche del 16 de diciembre. Encadenada: espera la repeticion de synt y synl de la tabla principal.
# Reanudable: relanzar con  cd ~/ibex-local/results/noche-20261216 && setsid nohup bash cola.sh > /dev/null 2>&1 &
O=$HOME/ibex-local/results/noche-20261216; B=$HOME/ibex-local/ibex-lib/raak/q2/scripts/barrido_cfg.py; P=${P:-8}
PREV=$HOME/ibex-local/results/tabla-principal-20261216/cola.log
S=$HOME/ibex-local/ibex-lib/raak/results/40-sdp-raiz; PY=$HOME/ibex-local/.venv/bin/python
cd $O; log() { echo "$(date '+%F %T') $*" >> cola.log; }
log "EN ESPERA de la repeticion de synt y synl"
until grep -q COLA_NOCHE_LISTA $PREV; do sleep 30; done
if [ ! -s $S/analisis.txt ]; then
  log "ETAPA 0 SDP fuera del solver"
  : > $S/cajas.tsv; while read -r f; do $O/bin/cajas "$f" 10 1 >> $S/cajas.tsv; done < $S/../39-reuso-bloques/lista.txt
  (cd $S && $PY sdp.py cajas.tsv > sdp.tsv 2> sdp.err && $PY sdp.py --tabla sdp.tsv > analisis.txt 2>> sdp.err)
  log "ETAPA 0 lista: $(wc -l < $S/sdp.tsv) subcajas"
fi
log "ETAPA 1 conjunto del articulo, 300 s";  python3 $B opt e1/opt.csv 300 $P cfg-opt.txt $(cat lista-coconut.txt | tr '\n' ' ') >> e1/opt.log 2>&1
log "ETAPA 2 sistemas, 900 s";               python3 $B csp e2/csp.csv 900 $P cfg-csp.txt $(cat lista-csp.txt | tr '\n' ' ') >> e2/csp.log 2>&1
log "COLA_NOCHE2_LISTA"
