#!/usr/bin/env bash
# test_q2_contencion con Q2_SLOPE = 1 y 2 (un proceso, prioridad baja): 48 problemas de Ibex (sistema extendido,
# 20 cajas, 10 puntos, cierre 1), los sistemas chicos de benchs/solver, las sinteticas con funciones y
# tests/q2_funciones.bch con los seis cierres.
D=$HOME/ibex-local/results/pendiente-20261217; T=$D/bin/test_q2_contencion
cd $HOME/ibex-local/ibex-lib
until grep -q LISTO $D/r2.txt 2>/dev/null; do sleep 20; done
: > $D/contencion.txt
for s in 1 2; do
  for f in benchs/optim/medium/*.bch benchs/optim/hard/*.bch raak/instancias/reales/*.bch raak/instancias/sinteticas-fun/*.bch raak/instancias/sinteticas-log/*.bch; do
    echo "slope=$s $(basename $f .bch) ext=1 fb=1 :: $(Q2_SLOPE=$s timeout 60 nice -n 19 "$T" "$f" 20 10 1 1 0 2>&1 | tail -2 | tr '\n' ' ')" >> $D/contencion.txt; done
  for f in $(find benchs/solver -name "*.bch" -size -60k | sort); do
    echo "slope=$s $(basename $f .bch) ext=0 fb=1 :: $(Q2_SLOPE=$s timeout 60 nice -n 19 "$T" "$f" 20 10 1 0 0 2>&1 | tail -2 | tr '\n' ' ')" >> $D/contencion.txt; done
  F=raak/q2/tests/q2_funciones.bch
  for fb in 0 1 2 3 4 5; do echo "slope=$s funciones fb=$fb :: $(Q2_SLOPE=$s nice -n 19 "$T" "$F" 2000 20 $fb 0 0 | tail -1)" >> $D/contencion.txt; done
done
echo CONTENCION_LISTA >> $D/contencion.txt
