#!/usr/bin/env bash
# Grosor de las filas (filas.cpp de results/42) con las opciones de productos y de funciones, sobre las 512 rutas.
# Dos procesos a la vez. La configuracion "base" (sin variables) debe reproducir results/42/filas.tsv.gz.
D=$HOME/ibex-local/results/productos-20261217; L=$HOME/ibex-local/ibex-lib/raak/results/42-grosor-filas/lista.txt
run() { name=$1; shift; : > $D/filas_$name.tsv; while read -r f; do env "$@" timeout 120 $D/bin/filas "$f" 5 1 >> $D/filas_$name.tsv 2>/dev/null; done < "$L"; echo "LISTO $name $(date +%T)" >> $D/filas.log; }
run base X=0 &
run prlin Q2_PR_LIN=1 &
wait
run flat Q2_FLAT=1 &
run prlin_flat Q2_PR_LIN=1 Q2_FLAT=1 &
wait
run prlin_flat_sym2 Q2_PR_LIN=1 Q2_FLAT=1 Q2_PR_SYM=2 &
run prlin_flat_sym3 Q2_PR_LIN=1 Q2_FLAT=1 Q2_PR_SYM=3 &
wait
echo FILAS_LISTAS >> $D/filas.log
