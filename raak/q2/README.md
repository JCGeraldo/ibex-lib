# Formas afines de grado 2 (`--arith=q2|q2kn|q2pc|q2full|q2sq|q2pr`)

Código del nuevo enfoque: cada restricción se evalúa como una forma F = c + aᵀz + zᵀQz, que se conserva completa
hasta el final y se acota una sola vez. Lo que cambia entre variantes es ese cierre final: término a término
(`q2`), k-nomial (`q2kn`), bloques producto cerrados con la regla exacta de Skalna y Hladík (`q2pc`, `q2full`),
k-nomial que además usa como bloques los cuadrados que vienen de la expresión (`q2sq`, del 9 de diciembre) y
también sus productos, cada uno con el rango exacto de Skalna y Hladík (`q2pr`, del 10 de diciembre).
El método está descrito en [`doc/README-q2-original.md`](doc/README-q2-original.md) y el cambio de enfoque en
[`doc/raak-cambio-de-enfoque.md`](doc/raak-cambio-de-enfoque.md).

## Origen

Copiado el 1 de diciembre de 2026 de `rilianx/raa-affine-arithmetic`, rama `raak`, commit `13898ab2`
(carpetas `ibex/q2`, `ibex/cli`, `ibex/patches`, `ibex/tests`, `ibex/results` y `notas/raak-qplib`). Autores y
licencia (MIT) en [`LICENSE-origen`](LICENSE-origen). Los archivos están tal cual, salvo lo indicado en
«Cambios respecto del origen».

## Contenido

| Carpeta | Qué hay |
|---|---|
| `src/` | `ibex_Quad2.h` (formas, evaluación y cierres), `ibex_LinearizerQuad2.h` (fila del LP), `prodk.h` (bloques producto), `ibex_LinearizerCount.h` (contador de llamadas y filas) |
| `cli/` | Fuentes de `ibexopt-raak` e `ibexsolve-raak`: las de `raak/cli` más `--arith=sh\|exact\|q2\|q2kn\|q2pc\|q2full\|q2sq\|q2pr` y `--ctc=default-xn+affine`. `raak/cli` queda como estaba, para reconstruir los binarios del parche 0015. |
| `patches/` | `0016` y `0017` (multiplicación exacta en ibex-affine), `0018-ibex-lib-soplex-…` (optimizaciones de SoPlex en ibex-lib), `soplex-4.0.2.timer.patch` y los cuatro parches de ibex-affine de `rilianx/exact-raf` (ver «Líneas base del artículo de la multiplicación exacta») |
| `tests/` | `test_q2_contencion` y `test_q2_cierre` (nuevas), `test_q2_validez`, `test_q2_ancho`, `affine_containment_check`, `bench_mult` |
| `scripts/` | `build.sh`, `prueba_contencion.sh`, barridos (`barrido_cfg.py`, `barrido_opt.py`, `barrido_solve.py`) y sus resúmenes |
| `instancias/fqf/` | 163 formas cuadráticas generadas con `instancias/gen_fqf.py` |
| `referencia/` | Resultados publicados en el repositorio de origen (SoPlex, 30 s y 120 s), para comprobar una compilación |

## Compilar

```
bash raak/q2/scripts/build.sh              # todo, en ~/ibex-q2
bash raak/q2/scripts/build.sh cli tests    # solo el CLI y las pruebas, después de editar src/ o cli/
```

`ROOT` cambia la carpeta de trabajo. El script se niega a usar `~/ibex-local`, donde están los binarios del
parche 0015 con los que se hicieron los experimentos de `results/24-final-0015`.

## Cambios respecto del origen

- `scripts/build.sh`: toma ibex-lib y los parches de este repo en vez de clonarlos, compila por etapas, usa
  `~/ibex-q2` por omisión y compila también las pruebas de `q2`.
- `patches/soplex-4.0.2.timer.patch`: el parche 0018 hace que CMake lo aplique pero no lo incluye; sin él la
  compilación con SoPlex falla. Viene de `ibex-team/ibex-lib`, commit `2db5d751`.
- No se copiaron `bench_q2.sh` ni `barrido_soplex.sh`, que tienen rutas fijas de otra máquina.
- `src/`, `tests/test_q2_validez.cpp`, `tests/test_q2_ancho.cpp`: modificados por el trabajo de rigor (abajo).

## Líneas base del artículo de la multiplicación exacta

Copiados el 10 de diciembre de 2026 de `rilianx/exact-raf` (commit `8421233`, licencia MIT, carpeta
`ibex/patches`), sin cambios y con sus nombres. `build.sh` los aplica en cadena después del 0017. El número 0018
se repite: el de SoPlex es de ibex-lib y el del cuadrado de Chebyshev de ibex-affine.

| Parche | Qué agrega | Cómo se usa |
|---|---|---|
| `0018-ibex-affine-cuadrado-chebyshev-af2` | fAF2 con el cuadrado de Chebyshev: la línea base S⁺ del artículo | `IBEX_AF2_SQR=cheb` con `--arith=af2` |
| `0019-ibex-affine-dos-esquinas-una-pasada` | La multiplicación E en un solo recorrido para dos esquinas | `--arith=exact` (mismo intervalo que antes, salvo redondeo) |
| `0020-ibex-affine-cuadrado-exacto` | Rango exacto del cuadrado (Proposición 4 del artículo) | `IBEX_SQR_EXACT=1` con `sh` o `exact` |
| `0021-ibex-affine-diagnostico-s-mas-ancho` | Contadores de productos en que fAF2 queda más ancho que SH o E | línea `EXACT-MULT stats` de `ibexopt-raak` |

En el vocabulario del artículo: S = `--arith=af2`, SH = `--arith=sh`, E = `--arith=exact`.

## Rigor en punto flotante

En el origen el redondeo se cubre con un margen relativo de 10⁻¹³ (`QUAD2_MARGIN`). Aquí se reemplazó por
cotas demostrables: cada forma lleva una cota g de su redondeo acumulado, las bandas de las funciones se
calculan con intervalos y la fila del LP no usa márgenes. Diseño, estado y resultados de las pruebas en
[`doc/DISENO_RIGOR.md`](doc/DISENO_RIGOR.md).

- Rigurosos los seis cierres: `q2`, `q2kn`, `q2pc`, `q2full`, `q2sq` y `q2pr`. En los que buscan bloques la búsqueda
  sigue en dobles; lo riguroso es la cota que se calcula con los bloques que entrega.
- `q2sq` y `q2pr` (secciones 8.2 y 8.3 del diseño) no cambian los otros cuatro: las listas de cuadrados y de
  productos solo se llenan con esos cierres.
- Con esos dos cierres, el cuadrado de un operando con parte cuadrática crea el símbolo de error antes de elevar
  al cuadrado (sección 8.4, del 15 de diciembre); `Q2_SQ_SYM=0` vuelve al producto de la sección 4.
- Sin rigor queda solo la aproximación cuadrática de funciones (`Q2_UNARY`), apagada por omisión.
- Con `q2pr`, cada producto anotado se acota junto con los términos lineales de sus símbolos de error, como la
  multiplicación E (sección 8.7, `results/49-productos-funciones`). Activo por omisión desde el 22 de diciembre;
  `Q2_PR_LIN=0` lo apaga.
- Opciones experimentales, rigurosas y apagadas por omisión (sin ellas nada cambia): `Q2_SLOPE` (pendiente de la
  linealización de funciones, sección 8.6, `results/46-pendiente-funciones`; el candidato es `Q2_SLOPE=6`) y
  `Q2_FLAT=1` (una función cuyo intervalo es más angosto que su linealización se guarda como intervalo, sección
  8.7).
- Retiradas el 22 de diciembre (último commit que las trae: `f7a370f2`): `Q2_SQ_LIN` y `Q2_SQ_SYM=2|3` (cierre
  conjunto de un cuadrado con su término lineal, sección 8.5, `results/44-cierre-conjunto`: mejoraba los rangos de
  Colville y Dixon y no las filas del LP) y `Q2_PR_SYM` (reducir el operando antes de un producto: resultado
  negativo).
- Pruebas: `bash raak/q2/scripts/prueba_contencion.sh` (unos 15 minutos con 8 procesos).
