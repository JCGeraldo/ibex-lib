#!/usr/bin/env bash
# Cota que da la fila sola (fobj) con q2kn y pendiente 0 y 4, sobre las 512 rutas de results/42 (un proceso, prioridad baja)
D=$HOME/ibex-local/results/pendiente-20261217; L=$HOME/ibex-local/ibex-lib/raak/results/42-grosor-filas/lista.txt
until grep -q CONTENCION_LISTA $D/contencion.txt 2>/dev/null; do sleep 20; done
for m in 0 4; do : > $D/fobj_m$m.tsv
  while read -r f; do Q2_SLOPE=$m timeout 120 nice -n 19 $D/bin/fobj "$f" 5 1 >> $D/fobj_m$m.tsv 2>/dev/null; done < "$L"; done
echo FOBJ_LISTO > $D/fobj.log
