# RAA-K en IBEX: prototipo y experimentos

Integración de **RAA-K** (reducción k-nomial por presupuesto diagonal, generalización del método
binomial de [B] a bloques de hasta k variables) en la aritmética afín de IBEX, más los experimentos
que la evalúan.

Trabajo local sobre dos repos fijados a un commit:

| Repo | Commit | Para qué |
|---|---|---|
| `rilianx/ibex-lib`, rama `pucv_practica` | `5e51fffc` | Optimizador `ibexopt04` y su opción `--lr` |
| `ibex-team/ibex-affine`, rama `update_affine` | `c219009c` | Aritmética afín (`AF_fAF2`) y relajaciones `art` / `compo` |

**Estado:** prototipo de investigación. La aritmética no es rigurosa: el margen de redondeo de la
reescritura es heurístico (falta la fase F6).

## Comparación AF2 / RAA / AA × k-nomial (plan 2026-09-21)

Sobre el prototipo se montó la comparación sistemática de tres aritméticas afines, cada una con y
sin reducción k-nomial (seis variantes), primero en rangos y luego dentro del solver:

| Documento | Contenido |
|---|---|
| [`docs/PLAN_COMPARACION.md`](docs/PLAN_COMPARACION.md) | El plan (Fases 0–4), estado de cada fase y bitácora |
| [`docs/FASE0_VERIFICACIONES.md`](docs/FASE0_VERIFICACIONES.md) | Línea 778 de `ibex_Affine2_fAF2.cpp`; inventario del plugin de Jordan Ninin |
| [`docs/FASE2_TRIGONOMETRICAS.md`](docs/FASE2_TRIGONOMETRICAS.md) | Seno/coseno: cuerda (Chebyshev de la RAA), min-range, mecanismo general; calidad medida |
| [`docs/FASE3_EXPERIMENTOS.md`](docs/FASE3_EXPERIMENTOS.md) | Nivel 1 (rangos) y nivel 2 (solver, ≥ 30 min por instancia): diseño, estrategia de cómputo y resultados |
| [`docs/CAMBIOS_CODIGO.md`](docs/CAMBIOS_CODIGO.md) | **Cada función agregada y qué hace** (parches 0001–0008, CLI, tests, scripts) |

CLI (`ibexopt-raak`): `--lr=xn|art|compo --arith=af2|raa|aa --knomial_k=0|3 --trig=auto|cheb|minrange|legacy`.
Parches: `0004` separa aritmética y k-nomial, `0005` corner test de la RAA, `0006` k-nomial en AA,
`0007` linearizador para AA, `0008` seno/coseno. Resultados en `results/`, una subcarpeta por tipo de experimento (ver `results/README.md`)
y análisis/gráficos con `analysis/*.py`.

## Resultados en una línea (prototipo RAA-K, septiembre 2026)

- **Implementación validada:** el port en C++ reproduce bit a bit la implementación de referencia en
  Python (`knomial.py`), y en 58 instancias QPLIB coincide con su métrica `af2_error` con diferencia
  relativa ≤ 1e-11.
- **Aislamiento:** donde RAA-K no mejora la cota, los resultados son **bit a bit** los de fAF2.
- **En el B&B** (133 instancias `easy` + `medium`, límite 60 s): la reescritura k-nomial reduce las
  celdas en las 11 instancias donde extrae bloques sin perder en ninguna, combinada con `compo`
  (media geométrica 0.88). Con `art` sola, empeora (1.09).
- **Ojo con la atribución:** las dos mejoras más grandes (`ex8_4_4bis`, ~10× menos nodos; `bearing`,
  −41%) vienen de la parte cuadrática de la **RAA de [A]** (cuadrados de Chebyshev), no del k-nomial.

Todo el detalle, con tablas y controles, está en [`docs/REPORTE_IBEX_BASELINE.md`](docs/REPORTE_IBEX_BASELINE.md)
(§1–§14). Un resumen corto en [`docs/RESUMEN_IBEX.md`](docs/RESUMEN_IBEX.md).

## Qué hay aquí

| Carpeta | Contenido |
|---|---|
| `docs/` | Reporte completo, resumen y `ENTORNO.md` (versiones, comandos y cómo reconstruir todo) |
| `patches/` | Cadena para ibex-affine sobre el commit c219009c: `0001`, `0002` y `0004` a `0015` (segfault de `LinearizerAffine2`, RAA-K, modos de aritmética, corner test, AA, trigonometría, búsqueda sin reservas y sin repetir cliques, cota rigurosa con residuo intervalar o redondeo dirigido, umbrales de la búsqueda relativos al tamaño de la forma). `raak-ibex-affine-consolidado.patch` es toda la cadena en un solo archivo. `0003` es el cambio de 2 líneas en este repo |
| `affine/ibex_KNomial.h` | El método: reescritura k-nomial y cota rigurosa de la parte cuadrática (copia legible del archivo que deja la cadena de parches) |
| `cli/` | `ibexopt-raak`: subclase de `Optimizer04Config` que habilita `--lr=art\|compo\|raak\|raakcompo` y el flag `--raak_k` |
| `scripts/` | Clonado, compilación, barridos, medición de tiempos y guardado de parches (pensados para WSL/Ubuntu) |
| `tests/` | Prueba dorada contra Python, prueba aritmética (contención, pendientes, radio) y el evaluador de QPLIB |
| `q2/` | Formas afines de grado 2 (`--arith=q2\|q2kn\|q2pc\|q2full`): fuentes, CLI, parches 0016 a 0018, pruebas y script de compilación, copiados de `rilianx/raa-affine-arithmetic` (commit `13898ab2`). Ver `q2/README.md` |
| `results/` | Todos los experimentos y sus resultados, en subcarpetas numeradas por tipo (línea base, prototipo, QPLIB, validación, trigonometría, rangos, solver, gráficos, informes); cada barrido lleva su `meta.txt`. Índice en `results/README.md`. Los logs por corrida no se incluyen por tamaño |

## El cambio en este repo

Una sola modificación, de 2 líneas, en `src/optim/ibex_Optimizer04Config.cpp`: `get_ctc()` ahora
envuelve también `raak` y `raakcompo` en `CtcPolytopeHull`, igual que hace con `xn`, `art` y `compo`.
Sin eso, las relajaciones nuevas se construyen pero no se usan.

## Cómo reproducir

Requiere Ubuntu (probado en WSL, Ubuntu 24.04, GCC 13.3, CMake 3.28).

```bash
mkdir -p ~/ibex-local && cp -r raak/scripts ~/ibex-local/scripts
cd ~/ibex-local/scripts
./wsl_clone.sh              # clona y fija ibex-lib e ibex-affine
# sobre ibex-affine (commit c219009c): git apply raak/patches/raak-ibex-affine-consolidado.patch
#   (equivale a aplicar 0001, 0002 y 0004..0015 en orden); 0003 ya esta en este repo
./wsl_build_ibexlib.sh && ./wsl_build_affine.sh && ./wsl_build_cli.sh   # el CLI se copia desde raak/cli
```

Uso del binario:

```bash
ibexopt-raak --lr=raakcompo --raak_k=3 -t 60 benchs/optim/medium/ex8_4_4bis.bch
```

`--raak_k`: `0` = fAF2 original · `1` = parte cuadrática de la RAA de [A] · `≥2` = RAA-K.
Forma actual: `--lr=art --arith=raa --knomial_k=6`, con `--knomial_budget=N` (presupuesto de la búsqueda de cliques, 0 = sin límite) y `--knomial_bound=interval|directed` (cómo se calcula la cota rigurosa).

Barridos y análisis: ver `docs/ENTORNO.md`, sección *Scripts*.

## Modos de la aritmética

| `--raak_k` | Productos | Cuadrados de formas compuestas |
|---|---|---|
| 0 | fAF2 (Vu, Sam-Haroud y Faltings 2004) | fAF2 |
| 1 | RAA de [A]: `Q` simetrizada, término a término | RAA de [A]: Chebyshev, rango exacto |
| ≥2 | Lo anterior + reescritura k-nomial (RAA-K) | Igual que k=1 |

En todos los modos, los errores de los factores se propagan como en fAF2: **falta portar el corner
test de [A]** (Ec. 16).

## Pendientes

- Rigor: acotar formalmente el redondeo de la reescritura (fase F6).
- Portar el corner test de [A] para tener su aritmética completa.
- Reescribir los objetivos QP de `benchs/optim` (familia `ex2_1_*`) como residuo + `Σ c·sqr(uᵀx)`:
  RAA-K solo actúa si el modelo llega ya reescrito (ver §13 del reporte).

## Licencia y créditos

El código de este directorio se deriva de IBEX (`ibex-lib`, LGPL) y del plugin `ibex-affine`
(GPL-3.0, Jordan Ninin), y se distribuye bajo las mismas licencias que el código del que deriva.
`cli/cli_ibexopt_raak.cpp` es una copia adaptada de `src/bin/ibexopt_config04.cpp` de este fork
(Ignacio Araya, Gilles Chabert).
`q2/` viene de `rilianx/raa-affine-arithmetic` (licencia MIT; autores en `q2/LICENSE-origen`).

**Papers:** [A] *Extending Affine Arithmetic with Bilinear Operators and non-parallel Envelopes*;
[B] *Greedy Bilinear Reduction via Diagonal Budgeting for Improved Affine Arithmetic Bounds*
(Araya, Madariaga, Geraldo-Ulloa, Ponce-Fernández). RAA-K generaliza [B] a bloques k-nomiales y es
trabajo nuevo, sin resultados publicados con los que compararse.
