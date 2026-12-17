#!/usr/bin/env bash
# test_q2_contencion con los modos experimentales de 8.5 (un proceso, prioridad baja), cierres 1, 4 y 5:
# 48 problemas de Ibex (sistema extendido, 20 cajas, 10 puntos) y tests/q2_funciones.bch con los seis cierres.
D=$HOME/ibex-local/results/cierre-conjunto-20261217; T=$D/bin/test_q2_contencion
cd $HOME/ibex-local/ibex-lib
: > $D/contencion.txt
for cfg in "1 1" "2 1" "3 1"; do set -- $cfg
  for f in benchs/optim/medium/*.bch benchs/optim/hard/*.bch raak/instancias/reales/*.bch; do
    for fb in 1 4 5; do
      out=$(Q2_SQ_SYM=$1 Q2_SQ_LIN=$2 timeout 60 nice -n 19 "$T" "$f" 20 10 $fb 1 0 2>&1 | tail -2 | tr '\n' ' ')
      echo "sym=$1 lin=$2 $(basename $f .bch) fb=$fb :: $out" >> $D/contencion.txt
    done
  done
  F=raak/q2/tests/q2_funciones.bch
  for fb in 0 1 2 3 4 5; do echo "sym=$1 lin=$2 funciones fb=$fb :: $(Q2_SQ_SYM=$1 Q2_SQ_LIN=$2 nice -n 19 "$T" "$F" 2000 20 $fb 0 0 | tail -1)" >> $D/contencion.txt; done
done
echo CONTENCION_LISTA >> $D/contencion.txt
