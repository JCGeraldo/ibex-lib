#!/usr/bin/env bash
# Compila Ibex + ibex-affine (parches 0001-0017 y 0018-0021 de rilianx/exact-raf) y el CLI ibexopt-raak / ibexsolve-raak con las formas afines de
# grado 2 (--arith=q2|q2kn|q2pc|q2full), todo desde este repo. Adaptado de ibex/build.sh de
# rilianx/raa-affine-arithmetic (commit 13898ab); ver ../README.md.
#
#   bash raak/q2/scripts/build.sh [etapas]      etapas: lib affine cli tests (por omision, las cuatro)
#   ROOT=/ruta/de/trabajo   por omision ~/ibex-q2. No usar ~/ibex-local: ahi estan los binarios del parche 0015.
#   LP_LIB=soplex|clp       por omision soplex (4.0.2, incluido en ibex-lib, con el parche 0018)
#
# Para iterar sobre src/ o cli/ basta "build.sh cli tests": las etapas lib y affine solo hacen falta una vez.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
Q2="$(cd "$HERE/.." && pwd)"                 # raak/q2
REPO="$(cd "$Q2/../.." && pwd)"              # raiz de ibex-lib
ROOT="${ROOT:-$HOME/ibex-q2}"
LP_LIB="${LP_LIB:-soplex}"
JOBS="${JOBS:-4}"
PREFIX="$ROOT/prefix"
STAGES="${*:-lib affine cli tests}"
if [ "$(realpath -m "$ROOT")" = "$(realpath -m "$HOME/ibex-local")" ]; then
  echo "ROOT=$ROOT es la carpeta de los binarios del parche 0015; elegir otra" >&2; exit 1
fi
mkdir -p "$ROOT"; cd "$ROOT"
has() { case " $STAGES " in *" $1 "*) return 0;; *) return 1;; esac; }

# 1. ibex-lib: copia de este repo (lo confirmado en la rama actual) + optimizaciones de SoPlex (parche 0018)
if has lib; then
  [ -d jcgeraldo-ibex-lib ] || git clone -q "$REPO" jcgeraldo-ibex-lib
  if [ "$LP_LIB" = soplex ]; then
    P18="$Q2/patches/0018-ibex-lib-soplex-optimizaciones-develop.patch"
    git -C jcgeraldo-ibex-lib apply --reverse --check "$P18" 2>/dev/null || git -C jcgeraldo-ibex-lib apply "$P18"
    # el parche 0018 hace que CMake aplique este archivo, pero no lo trae (viene de ibex-team/ibex-lib 2db5d751)
    cp "$Q2/patches/soplex-4.0.2.timer.patch" jcgeraldo-ibex-lib/lp_lib_wrapper/soplex/3rd/
  fi
  cmake -S jcgeraldo-ibex-lib -B jcgeraldo-ibex-lib/build -DCMAKE_BUILD_TYPE=Release -DLP_LIB="$LP_LIB" \
        -DCMAKE_INSTALL_PREFIX="$PREFIX" > ibexlib-cmake.log 2>&1
  make -C jcgeraldo-ibex-lib/build -j"$JOBS" > ibexlib-make.log 2>&1
  make -C jcgeraldo-ibex-lib/build install > ibexlib-install.log 2>&1
fi

# 2. ibex-affine en c219009c + parche consolidado (0001-0015) + 0016 + 0017 + 0018-0021 (exact-raf)
if has affine; then
  if [ ! -d ibex-affine ]; then
    git clone -q https://github.com/ibex-team/ibex-affine.git ibex-affine
    git -C ibex-affine checkout -q -B raak c219009cc6425826b760939b9486776f744ded96
    git -C ibex-affine apply "$REPO/raak/patches/raak-ibex-affine-consolidado.patch"
    git -C ibex-affine apply "$Q2/patches/0016-ibex-affine-multiplicacion-exacta.patch"
    git -C ibex-affine apply "$Q2/patches/0017-ibex-affine-multiplicacion-rapida.patch"
  fi
  # parches 0018-0021 de rilianx/exact-raf (S+ = fAF2 con cuadrado de Chebyshev, E en dos recorridos, cuadrado exacto y
  # contadores de productos); en cadena, una sola vez (marca: el contador s_wider del ultimo)
  if ! grep -q s_wider ibex-affine/src/arithmetic/ibex_ExactMult.h; then
    for p in 0018-ibex-affine-cuadrado-chebyshev-af2 0019-ibex-affine-dos-esquinas-una-pasada \
             0020-ibex-affine-cuadrado-exacto 0021-ibex-affine-diagnostico-s-mas-ancho; do
      git -C ibex-affine apply "$Q2/patches/$p.patch"
    done
  fi
  cmake -S ibex-affine -B ibex-affine/build -DCMAKE_BUILD_TYPE=Release -DIBEX_DIR="$PREFIX" \
        -DCMAKE_INSTALL_PREFIX="$PREFIX" > affine-cmake.log 2>&1
  make -C ibex-affine/build -j"$JOBS" > affine-make.log 2>&1
  make -C ibex-affine/build install > affine-install.log 2>&1
fi

# 3. CLI: fuentes de raak/q2/cli (las de raak/cli mas sh, exact y q2) y cabeceras de raak/q2/src
CLI="$ROOT/ibexopt-raak"
if has cli; then
  mkdir -p "$CLI/src/bin" "$CLI/src/q2"
  cp "$Q2/cli/cli_CMakeLists.txt"               "$CLI/CMakeLists.txt"
  cp "$Q2/cli/cli_Optimizer04Config_Affine.h"   "$CLI/src/ibex_Optimizer04Config_Affine.h"
  cp "$Q2/cli/cli_Optimizer04Config_Affine.cpp" "$CLI/src/ibex_Optimizer04Config_Affine.cpp"
  cp "$Q2"/src/*.h                              "$CLI/src/q2/"
  cp "$Q2/cli/cli_ibexopt_raak.cpp"             "$CLI/src/bin/ibexopt_raak.cpp"
  cp "$Q2/cli/cli_ibexsolve_raak.cpp"           "$CLI/src/bin/ibexsolve_raak.cpp"
  cp "$REPO/src/bin/parse_args.h"               "$CLI/src/bin/parse_args.h"
  cmake -S "$CLI" -B "$CLI/build" -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH="$PREFIX" > cli-cmake.log 2>&1
  make -C "$CLI/build" -j"$JOBS" > cli-make.log 2>&1
fi

# 4. pruebas
if has tests; then
  export PKG_CONFIG_PATH="$PREFIX/share/pkgconfig:$PREFIX/lib/pkgconfig:${PKG_CONFIG_PATH:-}"
  for t in affine_containment_check bench_mult test_q2_validez test_q2_ancho test_q2_contencion test_q2_cierre; do
    g++ -std=gnu++11 -O2 -msse3 -frounding-math -I"$Q2/src" "$Q2/tests/$t.cpp" $(pkg-config --cflags ibex-affine ibex) \
        -o "$ROOT/$t" $(pkg-config --libs ibex-affine ibex)
  done
fi
echo "listo ($STAGES): $CLI/build/ibexopt-raak, $CLI/build/ibexsolve-raak, pruebas en $ROOT"
