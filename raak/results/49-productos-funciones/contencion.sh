#!/usr/bin/env bash
# test_q2_contencion con las opciones de productos y funciones (dos procesos): problemas de Ibex, synt, synl
# (sistema extendido, 20 cajas, 10 puntos; cierres 1 y 5), sistemas chicos (cierres 1 y 5) y q2_funciones.bch (seis cierres).
D=$HOME/ibex-local/results/productos-20261217; export T=$D/bin/test_q2_contencion
cd $HOME/ibex-local/ibex-lib
run() { cfg=$1; f=$2; ext=$3; fb=$4; shift 4
  out=$(env "$@" timeout 90 "$T" "$f" 20 10 $fb $ext 0 2>&1 | tail -2 | tr '\n' ' '); echo "$cfg $(basename $f .bch) ext=$ext fb=$fb :: $out"; }
export -f run
{ for cfg in "linflat Q2_PR_LIN=1 Q2_FLAT=1" "linflat3 Q2_PR_LIN=1 Q2_FLAT=1 Q2_PR_SYM=3" "todo Q2_PR_LIN=1 Q2_FLAT=1 Q2_SLOPE=6 Q2_SQ_LIN=1 Q2_SQ_SYM=2"; do set -- $cfg; name=$1; shift
    for f in benchs/optim/medium/*.bch benchs/optim/hard/*.bch raak/instancias/reales/*.bch raak/instancias/sinteticas-fun/*.bch raak/instancias/sinteticas-log/*.bch; do for fb in 1 5; do echo "$name $f 1 $fb $*"; done; done
    for f in $(find benchs/solver -name "*.bch" -size -60k | sort); do for fb in 1 5; do echo "$name $f 0 $fb $*"; done; done
    for fb in 0 1 2 3 4 5; do echo "$name raak/q2/tests/q2_funciones.bch 0 $fb $*"; done
  done; } | xargs -P 2 -L 1 bash -c 'run "$@"' _ > $D/contencion.txt 2>&1
echo CONTENCION_LISTA >> $D/contencion.txt
