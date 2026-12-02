#!/usr/bin/env bash
# Prueba ligera de rigor de las formas de grado 2 (doc/DISENO_RIGOR.md, seccion 10): corre test_q2_contencion
# sobre los problemas de optimizacion (sistema extendido) y los sistemas de benchs/solver, con el cierre termino a
# termino y con el k-nomial, mas el sistema artificial tests/q2_funciones.bch y sus dos controles.
#   bash raak/q2/scripts/prueba_contencion.sh [salida]     ROOT=~/ibex-q2  P=8  CAJAS=30  PUNTOS=10  TLIM=120
# Termina con codigo 0 solo si ninguna corrida encontro fallas y los dos controles si las encontraron.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; Q2="$(cd "$HERE/.." && pwd)"; REPO="$(cd "$Q2/../.." && pwd)"
ROOT="${ROOT:-$HOME/ibex-q2}"; P="${P:-8}"; CAJAS="${CAJAS:-30}"; PUNTOS="${PUNTOS:-10}"; TLIM="${TLIM:-120}"
OUT="${1:-$ROOT/prueba_contencion.txt}"
export T="$ROOT/test_q2_contencion" CAJAS PUNTOS TLIM
[ -x "$T" ] || { echo "falta $T: correr scripts/build.sh tests" >&2; exit 2; }
cd "$REPO"
run() { out=$(timeout "$TLIM" "$T" "$1" "$CAJAS" "$PUNTOS" "$3" "$2" 0 2>&1 | tail -4 | tr '\n' ' '); echo "$(basename "$1" .bch) ext=$2 fb=$3 :: $out"; }
export -f run
{ for f in benchs/optim/medium/*.bch benchs/optim/hard/*.bch raak/instancias/reales/*.bch; do echo "$f 1 0"; echo "$f 1 1"; done
  find benchs/solver -name "*.bch" -size -60k | sort | while read -r f; do echo "$f 0 0"; echo "$f 0 1"; done
} | xargs -P "$P" -L 1 bash -c 'run $0 $1 $2' > "$OUT" 2>&1
ok=$(grep -c "sin fallas" "$OUT"); bad=$(grep -c "CON FALLAS" "$OUT"); tot=$(wc -l < "$OUT")
echo "barrido: $tot corridas, $ok sin fallas, $bad con fallas, $((tot - ok - bad)) sin terminar en $TLIM s (detalle en $OUT)"
F="$Q2/tests/q2_funciones.bch"; rc=0
for fb in 0 1; do "$T" "$F" 2000 20 "$fb" 0 0 | tail -1 | sed "s/^/funciones fb=$fb: /"; [ "${PIPESTATUS[0]}" = 0 ] || rc=1; done
for ctl in 1 2; do "$T" "$F" 300 20 0 0 "$ctl" | tail -1 | sed "s/^/control $ctl (debe decir CON FALLAS): /"; [ "${PIPESTATUS[0]}" = 1 ] || rc=1; done
[ "$bad" = 0 ] && [ "$rc" = 0 ] && echo "TODO BIEN" || { echo "HAY PROBLEMAS"; exit 1; }
