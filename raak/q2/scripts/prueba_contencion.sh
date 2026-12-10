#!/usr/bin/env bash
# Prueba ligera de rigor de las formas de grado 2 (doc/DISENO_RIGOR.md, secciones 8.1 y 10):
#   1. test_q2_contencion sobre los problemas de optimizacion (sistema extendido) y los sistemas de benchs/solver,
#      con los cierres termino a termino (0), k-nomial (1), bloques producto (2) y k-nomial con los cuadrados de la
#      expresion (4) y con cuadrados y productos de la expresion (5);
#   2. test_q2_cierre (cota de los bloques producto frente a su referencia en precision cuadruple) sobre los mismos
#      archivos, con pares (2) y con triples (3), y sobre matrices aleatorias;
#   3. el sistema artificial tests/q2_funciones.bch con los seis cierres, y los controles de las dos pruebas.
#   bash raak/q2/scripts/prueba_contencion.sh [salida]     ROOT=~/ibex-q2  P=8  CAJAS=30  PUNTOS=10  TLIM=120
# Termina con codigo 0 solo si ninguna corrida encontro fallas y los controles si las encontraron.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; Q2="$(cd "$HERE/.." && pwd)"; REPO="$(cd "$Q2/../.." && pwd)"
ROOT="${ROOT:-$HOME/ibex-q2}"; P="${P:-8}"; CAJAS="${CAJAS:-30}"; PUNTOS="${PUNTOS:-10}"; TLIM="${TLIM:-120}"
OUT="${1:-$ROOT/prueba_contencion.txt}"
export T="$ROOT/test_q2_contencion" TC="$ROOT/test_q2_cierre" CAJAS PUNTOS TLIM
[ -x "$T" ] && [ -x "$TC" ] || { echo "falta $T o $TC: correr scripts/build.sh tests" >&2; exit 2; }
cd "$REPO"
# run <bch> <ext> <fb> <prueba: n contencion, c cierre>
run() {
  if [ "$4" = c ]; then out=$(timeout "$TLIM" "$TC" "$1" "$CAJAS" "$3" "$2" "$PUNTOS" 0 2>&1 | tail -4 | tr '\n' ' '); else
    out=$(timeout "$TLIM" "$T" "$1" "$CAJAS" "$PUNTOS" "$3" "$2" 0 2>&1 | tail -4 | tr '\n' ' '); fi
  echo "$(basename "$1" .bch) prueba=$4 ext=$2 fb=$3 :: $out"; }
export -f run
{ for f in benchs/optim/medium/*.bch benchs/optim/hard/*.bch raak/instancias/reales/*.bch; do
    for fb in 0 1 2 4 5; do echo "$f 1 $fb n"; done; for fb in 2 3; do echo "$f 1 $fb c"; done; done
  find benchs/solver -name "*.bch" -size -60k | sort | while read -r f; do
    for fb in 0 1 2 4 5; do echo "$f 0 $fb n"; done; for fb in 2 3; do echo "$f 0 $fb c"; done; done
} | xargs -P "$P" -L 1 bash -c 'run $0 $1 $2 $3' > "$OUT" 2>&1
ok=$(grep -c "sin fallas" "$OUT"); bad=$(grep -c "CON FALLAS" "$OUT"); tot=$(wc -l < "$OUT")
echo "barrido: $tot corridas, $ok sin fallas, $bad con fallas, $((tot - ok - bad)) sin terminar en $TLIM s (detalle en $OUT)"
F="$Q2/tests/q2_funciones.bch"; rc=0
for fb in 0 1 2 3 4 5; do "$T" "$F" 2000 20 "$fb" 0 0 | tail -1 | sed "s/^/funciones fb=$fb: /"; [ "${PIPESTATUS[0]}" = 0 ] || rc=1; done
for ctl in 1 2; do "$T" "$F" 300 20 0 0 "$ctl" | tail -1 | sed "s/^/control $ctl (debe decir CON FALLAS): /"; [ "${PIPESTATUS[0]}" = 1 ] || rc=1; done
for fb in 2 3; do "$TC" --aleatorio 20000 "$fb" 20 0 | tail -1 | sed "s/^/cierre aleatorio fb=$fb: /"; [ "${PIPESTATUS[0]}" = 0 ] || rc=1; done
"$TC" --aleatorio 5000 2 20 1 | tail -1 | sed "s/^/control del cierre (debe decir CON FALLAS): /"; [ "${PIPESTATUS[0]}" = 1 ] || rc=1
[ "$bad" = 0 ] && [ "$rc" = 0 ] && echo "TODO BIEN" || { echo "HAY PROBLEMAS"; exit 1; }
