#!/usr/bin/env bash
# Detiene el barrido a la hora dada (por omision, las proximas 07:50) si todavia no termino.
#   setsid nohup bash vigia.sh [HH:MM] > /dev/null 2>&1 &
O=$HOME/ibex-local/results/tabla-principal-20261216; H=${1:-07:50}
cd $O; log() { echo "$(date '+%F %T') $*" >> cola.log; }
fin=$(date -d "today $H" +%s); [ "$fin" -le "$(date +%s)" ] && fin=$(date -d "tomorrow $H" +%s)
log "VIGIA: detiene el barrido a las $(date -d @$fin '+%F %H:%M') si no termino"
while [ "$(date +%s)" -lt "$fin" ]; do grep -q COLA_TABLA_LISTA cola.log && exit 0; sleep 30; done
grep -q COLA_TABLA_LISTA cola.log && exit 0
for pid in $(pgrep -f "bash cola.sh"); do [ "$(readlink /proc/$pid/cwd)" = "$O" ] && kill $pid; done
for pid in $(pgrep -f "barrido_cfg.py opt e1/opt.csv"); do [ "$(readlink /proc/$pid/cwd)" = "$O" ] && kill $pid; done
sleep 1
for pid in $(pgrep -f "$O/bin/ibexopt-raak"); do kill $pid; done
sleep 2
log "DETENIDA por el vigia: $(( $(wc -l < e1/opt.csv) - 1 )) de 1105 corridas escritas; quedan $(pgrep -fc "$O/bin/ibexopt-raak") procesos"
