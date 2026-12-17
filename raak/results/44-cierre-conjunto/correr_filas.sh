#!/usr/bin/env bash
# tres configuraciones del cierre experimental sobre la lista de results/42 (un proceso, prioridad baja)
D=$HOME/ibex-local/results/cierre-conjunto-20261217
L=$HOME/ibex-local/ibex-lib/raak/results/42-grosor-filas/lista.txt
B=$HOME/ibex-local/results/cierre-conjunto-20261217/bin/filas
for cfg in "1 0" "1 1" "2 1"; do set -- $cfg
  out=$D/filas_sym$1_lin$2.tsv; : > $out
  while read -r f; do Q2_SQ_SYM=$1 Q2_SQ_LIN=$2 timeout 120 nice -n 19 "$B" "$f" 5 1 >> $out 2>/dev/null || echo "$f" >> $D/fallas_sym$1_lin$2.txt; done < "$L"
  echo "LISTO $cfg $(date +%T)" >> $D/log.txt
done
echo FILAS3_LISTA >> $D/log.txt
