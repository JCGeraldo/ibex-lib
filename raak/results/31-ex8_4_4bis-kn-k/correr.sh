#!/usr/bin/env bash
# ex8_4_4bis con q2kn y Q2_KN_K = 3..6, mas sh y exact como control, en una sesion (binario congelado el 2026-12-03).
#   bash correr.sh
B=$HOME/ibex-local/results/q2pc-rigor-20261203/bin/rig/ibexopt-raak
F=$HOME/ibex-local/ibex-lib/benchs/optim/medium/ex8_4_4bis.bch
T=${T:-900}
cd "$(dirname "$0")"; mkdir -p logs
{ date '+fecha: %F %T'; md5sum $B; echo "T=$T s, 6 corridas en paralelo, semilla por omision"; } > meta.txt
run() { local tag=$1 arith=$2 k=$3
  if [ -n "$k" ]; then Q2_KN_K=$k timeout $((T*2)) $B $F --lr=art --arith=$arith -t $T > logs/$tag.log 2>&1
  else timeout $((T*2)) $B $F --lr=art --arith=$arith -t $T > logs/$tag.log 2>&1; fi; }
run sh sh "" & run exact exact "" &
for k in 3 4 5 6; do run q2kn_k$k q2kn $k & done
wait; echo LISTO >> meta.txt
