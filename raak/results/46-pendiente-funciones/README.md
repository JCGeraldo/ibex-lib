# Pendiente de la linealización de funciones (17 de diciembre de 2026, experimental)

Por qué `q2` pierde de forma estable frente a E en `harker`, `ex7_2_3` y `ex8_2_4` (`43-conjunto-articulo`), y una
opción nueva, apagada por omisión, que lo corrige. Diseño en `q2/doc/DISENO_RIGOR.md`, sección 8.6. **Queda por
decidir si se activa.** Las primeras corridas (`r1.txt` a `r5.txt`) son de celdas: se hicieron con prioridad baja
mientras corría el barrido nocturno y sus tiempos no son comparables. Al final hay un barrido con tiempos.

## La causa

`q2` linealiza cada función (xᵏ con k ≥ 3, exp, log, …) con la pendiente de la secante, que da la banda más
angosta (Chebyshev). Pero la banda más angosta no es la mejor cota. Para x³ en [1, 3]:

| Pendiente | Fila | Grosor | Cota inferior de la fila en la caja |
|---|---|---:|---:|
| Secante, 13 (`q2` hoy) | 13x − 12 + [−6,04; 0] | 6,04 | −5,04 |
| Promedio, 12,5 (es la fila de E) | | 6,51 | −4,51 |
| Derivada en el punto medio, 12 | 12x − 16 + [0; 7] | 7,00 | −4,00 |

La fila de E para x³ (producto x·x·x) coincide exactamente con la del promedio de las dos pendientes
(`terminos.txt`). En `harker`, cuyo objetivo es una suma de cuadrados y cubos en [0, 100], la fila de `q2` es 12 %
más angosta que la de E y da una cota inferior peor en todas las cajas, por 15 % del grosor (`filas_harker.txt`).
El grosor, que es la medida de `42-grosor-filas` y del artículo de la multiplicación exacta, no ve esto.

## La opción

`Q2_SLOPE` elige la pendiente; la banda se calcula igual y es rigurosa con cualquiera.

| Valor | Pendiente |
|---|---|
| 0 (por omisión) | Secante |
| 1 | Derivada en el punto medio del dominio |
| 2 | Promedio de las dos |
| 4, 5 | Como 1 y 2, pero solo en las funciones cuyo resultado no entra después en un producto ni en otra función; en las demás, la secante |
| 6, 7 | Como 4 y 5, y además solo si la función es convexa o cóncava en todo el dominio (la segunda derivada no cambia de signo) |

| Archivo | Qué es |
|---|---|
| `r1.txt` | Las cuatro instancias con pendientes 0, 1 y 2 |
| `r2.txt`, `analisis_todas.txt` | Pendientes 1 y 2 en 247 instancias: las del artículo que `q2kn` resuelve en menos de 60 s, y `synt` y `synl` |
| `r3.txt`, `analisis_estructural.txt` | Modos 4 y 5 en las mismas, más `harker` |
| `r4.txt` | Modo 4 con cuatro holguras de la fila (ruido), y `launch` con la secante |
| `r5.txt`, `analisis_convexa.txt` | Modos 6 y 7 en las mismas 248 |
| `terminos.txt`, `filas_harker.txt`, `fobj.cpp` | Cota que da la fila sola, término a término y en `harker` y `ex7_2_3` |
| `correr.sh`, `analisis.py`, `contencion.sh` | Guiones |

Columnas de `r*.txt`: instancia, cierre, `Q2_SLOPE`, holgura, estado, celdas, segundos. Binario de diagnóstico
(fuentes de trabajo del 17 de diciembre más `../36-ruido-q2pr/holgura.patch`), listas y salida de la contención en
`~/ibex-local/results/pendiente-20261217`. Las celdas con pendiente 0 son las de los barridos (comprobado en las
cuatro instancias).

## Resultados

**Por omisión no cambia nada.** Con el código final y sin variables de entorno, la salida de `filas` sobre las 512
rutas es idéntica byte a byte a `../42-grosor-filas/filas.tsv.gz`, y las celdas de las instancias probadas con
`Q2_SLOPE=0` son las de los barridos.

**Las tres pérdidas** (celdas de `q2kn`; entre paréntesis, mínimo y máximo con cinco holguras):

| Instancia | E | Secante | Modo 4 | Modo 5 |
|---|---:|---:|---:|---:|
| `harker` | 52 784 | 79 274 (79 108 a 80 010) | 26 460 (26 186 a 26 730) | 47 380 |
| `ex8_2_4` | 3 454 | 5 104 (5 052 a 5 104) | 3 006 (3 000 a 3 008) | 3 006 |
| `ex7_2_3` | 17 532 | 27 544 (24 484 a 35 706) | 17 530 (16 612 a 28 876) | 14 616 |

En `harker` el promedio (modo 5) da la fila de E y casi sus celdas; la derivada en el punto medio da la mitad.

**Cambiar la pendiente en todas las funciones no sirve** (pendientes 1 y 2, celdas frente a la secante):

| | Artículo (203) | `synt` (20) | `synl` (24) |
|---|---:|---:|---:|
| Punto medio | 0,994 | 1,439 | 0,991 |
| Promedio | 0,994 | 1,224 | 0,949 |

En `synt` las funciones entran en productos y ahí la banda angosta vale más que la cota de la fila: 11 de 12
instancias que cambian empeoran, hasta 3 veces.

**Con la regla estructural** (modos 4 y 5) `synt` y `synl` no cambian, porque todas sus funciones entran en
productos. En las 204 del artículo:

| | Celdas frente a la secante | Cambian | Ganan | Pierden | `q2kn` / E (202 comunes) | Pierde frente a E |
|---|---:|---:|---:|---:|---:|---:|
| Secante | 1 | | | | 0,864 | 35 |
| Modo 4 | 0,988 | 55 | 21 | 17 | 0,854 | 35 |
| Modo 5 | 0,995 | 52 | 16 | 17 | 0,860 | 32 |
| Modo 6 | 0,989 | 55 | 21 | 17 | 0,854 | 37 |
| Modo 7 | 1,000 | 51 | 14 | 19 | 0,864 | 34 |

Las mayores pérdidas del modo 4 son `launch` (134 → 384) y `bearing` (9 706 → 16 062). Las dos son ruido: `launch`
da entre 108 y 466 celdas con la secante y entre 116 y 466 con el modo 4 según la holgura, y `bearing` ya se
midió en `37-simbolo-cuadrado`.

**Validez.** `test_q2_contencion` con las pendientes 1 y 2 sobre los problemas de Ibex, `synt`, `synl`, los
sistemas chicos y `q2_funciones.bch`: 350 corridas sin fallas con cada pendiente, ninguna con fallas; las otras 10
son sistemas de 400 a 1 000 variables que no terminan en 60 s. Los modos 4 y 5 usan en cada función una de esas
pendientes.

**La cota que da la fila, en todas las instancias** (`resumen_cotas.txt`; `fobj` sobre las 512 rutas de
`42-grosor-filas`). Instancias en que `q2kn` es mejor, igual o peor que E, tomando por instancia la mediana de
(cota de `q2kn` − cota de E) / grosor de E, con 1 % de margen:

| Conjunto | n | Grosor: angosta / igual / gruesa | Cota inferior: mejor / igual / peor | Cota superior: mejor / igual / peor |
|---|---:|---:|---:|---:|
| `fqf` | 54 | 36 / 18 / 0 | 33 / 21 / 0 | 17 / 37 / 0 |
| `synq` | 78 | 78 / 0 / 0 | 52 / 15 / 11 | 55 / 12 / 11 |
| `synl` | 24 | 21 / 2 / 1 | 22 / 1 / 1 | 21 / 3 / 0 |
| `synt` | 24 | 18 / 6 / 0 | 16 / 7 / 1 | 17 / 6 / 1 |
| Artículo, secante | 221 | 53 / 153 / 15 | 27 / 180 / 14 | 25 / 190 / 6 |
| Artículo, modo 4 | 220 | 56 / 136 / 28 | 37 / 163 / 20 | 29 / 178 / 13 |

Una fila más angosta no implica mejor cota de cada lado: en `synq` la fila de `q2kn` es más angosta en las 78
instancias y su cota inferior es peor que la de E en 11. Con el modo 4 hay más filas gruesas y más instancias en
los dos extremos: la medida por lado tampoco decide sola, y lo que cuenta es el efecto en el solver. Las que más
empeoran con el modo 4 son `rastrigin` y `hs099`, con cosenos sumados al objetivo sobre dominios anchos: la tangente
en el punto medio sirve cuando la función es convexa o cóncava en el dominio y no cuando oscila. Los modos
6 y 7 exigen eso además de la regla estructural: `hs099` pasa de 2 664 celdas con la secante y 3 116 con el modo
4 a 2 484 con el modo 6. En el promedio y en las tres pérdidas el modo 6 da lo mismo que el 4; es la regla que se
puede enunciar con más limpieza (tangente en el punto medio para funciones convexas o cóncavas que no entran en
un producto).

Con la secante, las instancias reales en que la fila de `q2kn` da peor cota que la de E son `avion2`, `hs107`,
`portfl1`, `modele_opti`, `3pk-borne`, `odfits`, `rosenbrock10`, `chembis`, `harker` y la familia `schwefel5`.

## Barrido con tiempos (06:14 a 06:39, máquina libre)

Las 215 instancias del artículo que alguna variante resuelve en 300 s, con E, `q2kn` y `q2pr`, y los dos cierres
con `Q2_SLOPE=6` (`q2kn_s6`, `q2pr_s6`). Un solo binario (el de diagnóstico), P = 8, 300 s, una sesión
(`e1/opt.csv`, `analisis_barrido.txt`, `cfg-opt.txt`, `lista-opt.txt`, `cola.sh`, `meta.txt`).

| | E | `q2kn` | `q2kn_s6` | `q2pr` | `q2pr_s6` |
|---|---:|---:|---:|---:|---:|
| Resueltas, de 215 | 212 | 214 | 214 | 214 | 214 |
| Celdas / tiempo frente a E, 211 comunes | 1 | 0,882 / 0,839 | 0,872 / 0,820 | 0,863 / 0,853 | 0,857 / 0,835 |
| Gana / empata / pierde frente a E, en celdas | | 60 / 112 / 39 | 68 / 102 / 41 | 62 / 119 / 30 | 68 / 111 / 32 |
| Tiempo total en las 211 comunes, s | 1 941 | 1 851 | 1 726 | 1 617 | 1 494 |

La regla frente a la secante: `q2kn_s6` / `q2kn` 0,989 en celdas y 0,978 en tiempo (gana 21, empata 176, pierde
17); `q2pr_s6` / `q2pr` 0,993 y 0,980. Sin inconsistencias de óptimo. Los cambios grandes de tiempo son los
esperados: `harker` de 186,7 s a 59,2 s (E: 139,3 s), `ex8_2_4` de 15,4 a 9,4, `ex7_2_3` de 8,9 a 6,0, `hs099` de
14,2 a 12,2; el único aumento grande es `bearing` (22,1 a 43,5 s), que es ruido de la búsqueda
(`37-simbolo-cuadrado`).

## Lectura

- La pendiente importa tanto como el cierre en las instancias con funciones sueltas: en `harker` cambia las celdas
  por un factor 3.
- La banda más angosta no es la mejor fila. Para una función convexa sumada al objetivo, la tangente en el punto
  medio da mejor cota que la paralela a la secante; cuando la función entra en un producto, la banda angosta
  manda. De ahí la regla estructural.
- En promedio la ganancia es chica (1 % de celdas en el conjunto del artículo), porque pocas instancias tienen
  funciones sumadas directamente; pero elimina las tres pérdidas estables frente a E que quedaban sin explicar.
- El barrido con tiempos confirma lo medido en celdas: 1 % menos de celdas y 2 % menos de tiempo en promedio, con
  los dos cierres, sin perder ninguna instancia. La mejor combinación medida es `q2pr` con la regla: 0,857 de las
  celdas y 0,835 del tiempo de E. Falta probarla en las instancias que nadie resuelve en 300 s y en las sintéticas
  con tiempos (en celdas, `synt` y `synl` no cambian).
- Para el artículo: conviene reportar, además del grosor, la cota que da la fila.

**Añadido el 18 de diciembre:** en las 12 instancias largas cuyas filas cambian (más `hs101` y `hs102`), a 1800 s,
la regla no aporta: ninguna cota al corte mejora en más de 1 % de la brecha y empeora en `hs090` y `hs101`. Ver
`50-largas-pendiente-flat`.
