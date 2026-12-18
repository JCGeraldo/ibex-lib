#!/usr/bin/env bash
# Ruido de la busqueda en las instancias que mas cambian con las opciones: cinco holguras de la fila (Q2_HOLGURA)
# con q2pr sin opciones, con Q2_PR_LIN=1 y con Q2_PR_LIN=1 Q2_FLAT=1. 120 s, tres procesos de prioridad baja. Solo celdas.
D=$HOME/ibex-local/results/productos-20261217; B=$D/bin/ibexopt-raak
C=$HOME/ibex-local/results/noche-20261216/coconut; S=$HOME/ibex-local/ibex-lib/raak/instancias/sinteticas-fun
cd $D/ruido; : > runs.txt
for i in $S/synt_n08_d50_s3 $S/synt_n08_d90_s3 $S/synt_n10_d50_s2 $S/synt_n08_d50_s1 $C/ex7_2_3 $C/ex14_1_7 $C/concon $C/ex14_2_4 $C/hs104 $C/ex7_2_8; do
  for c in base lin linflat; do for h in 0 1e-14 1e-13 1e-12 1e-11; do echo "$i $c $h"; done; done; done > lista.txt
run() { case $2 in base) e="X=0";; lin) e="Q2_PR_LIN=1";; linflat) e="Q2_PR_LIN=1 Q2_FLAT=1";; esac
  out=$(env $e Q2_HOLGURA=$3 nice -n 19 "$B" "$1.bch" --lr=art --arith=q2pr -t 120 2>&1)
  st=$(echo "$out" | command grep -q "time limit" && echo TIME || (echo "$out" | command grep -q "\[passed\]" && echo OK || echo ERR))
  cells=$(echo "$out" | command grep -i "number of cells" | command grep -o "[0-9]*" | tail -1)
  echo "$(basename $1) $2 $3 $st $cells" >> runs.txt; }
export -f run; export B
xargs -P 3 -L 1 bash -c 'run $0 $1 $2' < lista.txt
echo RUIDO_LISTO >> runs.txt
