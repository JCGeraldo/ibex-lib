#!/usr/bin/env bash
# Pendiente de la linealizacion de funciones (Q2_SLOPE: 0 secante, 1 derivada en el punto medio, 2 promedio) en el
# solver, binario de diagnostico (fuentes de trabajo del 17-12 + holgura.patch). uso: correr.sh lista.txt salida.txt [P=3]
D=$HOME/ibex-local/results/pendiente-20261217; export B=$D/bin/ibexopt-raak
run() { f=$1; a=$2; s=$3; h=$4; out=$(Q2_SLOPE=$s Q2_HOLGURA=$h nice -n 19 "$B" "$f" --lr=art --arith=$a -t ${TL:-300} 2>&1)
  st=$(echo "$out" | grep -q "time limit" && echo TIME || (echo "$out" | grep -q "\[passed\]" && echo OK || echo ERR))
  cells=$(echo "$out" | grep -i "number of cells" | grep -o "[0-9]*" | tail -1); t=$(echo "$out" | grep -i "cpu time used" | grep -o "[0-9.]*" | head -1)
  echo "$(basename $f .bch) $a $s $h $st $cells $t" >> $OUT; }
export -f run; export OUT=$D/$2
xargs -P ${3:-3} -L 1 bash -c 'run $0 $1 $2 $3' < $1
echo LISTO >> $OUT
