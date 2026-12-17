#!/usr/bin/env bash
# Ruido de la busqueda en las instancias donde q2 pierde frente a E en results/43: cinco holguras de la fila
# (Q2_HOLGURA, binario de diagnostico de results/36) con q2kn y q2pr, 300 s. Tres procesos de prioridad baja.
D=$HOME/ibex-local/results/ruido-perdidas-20261217; B=$HOME/ibex-q2/ibexopt-raak-holgura2/build/ibexopt-raak
C=$HOME/ibex-local/results/noche-20261216/coconut
cd $D; : > runs.txt
for i in ex8_4_5bis ex7_2_3 ex8_2_4 harker hhfair; do for a in q2kn q2pr; do for h in 0 1e-14 1e-13 1e-12 1e-11; do echo "$i $a $h"; done; done; done > lista.txt
run() { out=$(Q2_HOLGURA=$3 nice -n 19 "$B" "$C/$1.bch" --lr=art --arith=$2 -t 300 2>&1); 
  st=$(echo "$out" | grep -q "time limit" && echo TIME || (echo "$out" | grep -q "\[passed\]" && echo OK || echo ERR))
  cells=$(echo "$out" | grep -i "number of cells" | grep -o "[0-9]*" | tail -1); t=$(echo "$out" | grep -i "cpu time used" | grep -o "[0-9.]*" | head -1)
  echo "$1 $2 $3 $st $cells $t" >> runs.txt; }
export -f run; export B C
xargs -P 3 -L 1 bash -c 'run $0 $1 $2' < lista.txt
echo RUIDO_LISTO >> runs.txt
