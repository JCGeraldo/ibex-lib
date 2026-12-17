# El conjunto del artículo de la multiplicación exacta, y sistemas de ecuaciones (17 de diciembre de 2026)

Las instancias del manifiesto de `rilianx/exact-raf` (291 de sus 298; las otras 7 no están en nuestras copias) con
S⁺ (`splus`), SH (`sh`), E (`exact`), `q2kn` y `q2pr`, a 300 s, y 17 sistemas de ecuaciones de `benchs/solver` con
`ibexsolve-raak` y las mismas variantes, a 900 s. Un solo binario (fuentes del commit `e4280b04`, `meta.txt`),
P = 8, semilla por omisión. Corrió de 23:25 a 03:25 (optimización) y de 03:25 a 03:53 (sistemas).

| Archivo | Qué es |
|---|---|
| `e1/opt.csv` | Las 1 455 corridas de optimización |
| `e2/csp.csv` | Las 85 corridas de sistemas |
| `analisis.py`, `analisis.txt` | Tablas (`python3 analisis.py RUTA/exact-raf` agrega el cruce con su tabla 4 y sus resultados) |
| `manifiesto.csv`, `lista-coconut.txt`, `lista-csp.txt`, `cfg-opt.txt`, `cfg-csp.txt`, `cola.sh`, `cola.log`, `meta.txt` | Instancias, configuración y cola |

Entre las 23:55 y las 00:04 hubo en la máquina un proceso más, de prioridad baja (mediciones de `44-cierre-conjunto`).

## Optimización: 291 instancias, 300 s

| Conjunto | n | S⁺ | SH | E | `q2kn` | `q2pr` |
|---|---:|---:|---:|---:|---:|---:|
| `easy` | 100 | 96 | 97 | 97 | 97 | 97 |
| `medium` | 42 | 39 | 38 | 38 | 38 | 38 |
| `hard` | 8 | 8 | 8 | 8 | 8 | 8 |
| `others` | 8 | 4 | 4 | 4 | 4 | 4 |
| `blowup` | 17 | 13 | 13 | 13 | 13 | 13 |
| `unsolved` | 27 | 1 | 1 | 1 | 1 | 1 |
| `coconutbenchmark-library2` | 89 | 52 | 51 | 51 | 53 | 53 |
| **Todas** | 291 | 213 | 212 | 212 | 214 | 214 |
| Dentro de 10 s | | 185 | 185 | 185 | 188 | 189 |
| Dentro de 60 s | | 198 | 199 | 198 | 203 | 203 |

Sin inconsistencias de óptimo. Ninguna variante termina 64. `q2kn` resuelve `alkyl`, `haifas` y `hs088`, que E no; E
resuelve `srcpm`, que `q2kn` no. Terminan sin alcanzar la precisión con todas las variantes (`ERROR` en el CSV):
`3pk`, `ex8_4inf-1`, `ex8_5_6-1`, `like`, `like-1`, `modele_opti`, `ship`, `test_infinity3`, `test_infinity4`;
`robot` no entrega resultado con ninguna (el proceso no responde dentro del límite y el barrido lo corta); `ex7_3_6` y `launch__coconut` salen infactibles con todas. `alkyl` y `hs088` no alcanzan la
precisión con `sh` y `exact`, y `ex14_2_4` con `splus`.

**Sobre las 210 que resuelven las cinco** (celdas / tiempo, media geométrica; entre paréntesis, las instancias
donde gana, empata y pierde en celdas, con 5 % de margen):

| | Todas (210) | de 1 s o más (74) | `medium` (37) | `coconut…library2` (51) | `hard` (8) |
|---|---:|---:|---:|---:|---:|
| SH / S⁺ | 0,993 / 1,036 | 0,997 / 1,025 | 0,988 | 0,979 | 0,810 |
| E / SH | 1,008 / 0,999 | 1,007 / 1,000 | 1,004 | 0,994 | 0,999 |
| `q2kn` / E | 0,884 / 0,839 (59, 112, 39) | 0,781 / 0,739 | 0,728 | 0,805 | 1,063 |
| `q2pr` / E | 0,865 / 0,852 (61, 119, 30) | 0,733 / 0,747 | 0,732 | 0,806 | 0,892 |
| `q2pr` / `q2kn` | 0,979 / 1,016 (21, 181, 8) | 0,935 / 1,010 | 1,005 | 1,001 | 0,839 |

En las 64 que nadie termina, la mejor cota inferior al corte la tiene `q2kn` en 26, `q2pr` en 13, SH en 10, E en 9
y S⁺ en 6; en 19 son iguales.

**Donde más gana `q2kn` frente a E** (celdas): `alkylbis` (90 contra 12 558), `dualc5` (0,09), `dualc1` (0,12),
`meanvar` (0,13), `hs117` (0,15), `avgasa` (0,20), `ex2_1_9bis` (0,27), `ship-1` (0,37), `ex6_2_8`, `ex6_2_10`.

**Donde más pierde:**

| Instancia | E | `q2kn` | `q2pr` |
|---|---:|---:|---:|
| `hhfair` | 30 238 | 196 706 | 16 942 |
| `ex8_4_5bis` | 7 496 | 18 750 | 5 908 |
| `chem`, `chem-1` | 63 196 | 112 666 | 64 828 |
| `ex8_4_4bis` | 10 294 | 17 368 | 9 586 |
| `ex7_2_3` | 17 532 | 27 544 | 27 544 |
| `harker` | 52 784 | 79 274 | 79 274 |
| `chembis` | 39 384 | 58 334 | 39 414 |
| `ex8_2_4` | 3 454 | 5 104 | 5 104 |

**¿Ruido o efecto?** (`ruido-perdidas/`: cinco holguras de la fila, de 0 a 10⁻¹¹, con el binario de diagnóstico de
`36-ruido-q2pr`; celdas mínimas y máximas entre las corridas que terminan en 300 s.)

| Instancia | E | `q2kn` | `q2pr` | Lectura |
|---|---:|---:|---:|---|
| `hhfair` | 30 238 | 17 888 a 24 124, y dos de cinco no terminan | 16 942 a 24 040 | Ruido: los dos cierres dan lo mismo (media 21 000) y menos que E; el 196 706 de la tabla es una corrida mala |
| `ex8_4_5bis` | 7 496 | 18 750 las cinco | 5 908 las cinco | Efecto real; `q2pr` lo corrige |
| `ex7_2_3` | 17 532 | 24 484 a 35 706 | igual | Pérdida real, sin explicar: en promedio su fila es más angosta que la de E |
| `harker` | 52 784 | 79 108 a 80 010 | igual | Pérdida real, sin explicar: su fila es 12 % más angosta que la de E |
| `ex8_2_4` | 3 454 | 5 052 a 5 104 | igual | Pérdida real; el 70 % de las evaluaciones de `q2` falla (caja de ±10⁸ con exponenciales) y esas restricciones quedan sin fila |

Las evaluaciones fallidas no son una causa general: de las 211 que resuelven `q2kn` y E, 23 tienen alguna y 4 de
ellas pierden más de 5 %: `ex8_2_4` (70 % de fallas), `concon` (4 %), y `ex8_4_5bis` y `ex8_4_5-1`, con menos de
1 %. En `hhfair` la corrida sin holgura de `q2kn` no termina aquí en 300 s (en el barrido terminó en 291 s).

**Subconjunto de su tabla 4** (108 instancias en que S encierra algún producto más ancho que E; 74 resueltas por
las cinco): `q2kn` / E 0,912 / 0,890; `q2pr` / E 0,860 / 0,906. E / SH 1,025 en celdas.

**Frente a sus resultados** (E a 60 s, con CLP): resuelven 201 de estas 291 y aquí 198; en las 195 comunes las
celdas coinciden en 53 y el cociente (aquí / allá) es 0,864. La diferencia es el solver de LP (aquí SoPlex).

## Sistemas: 17, 900 s

Terminan 16 con las cinco variantes (`Trigexp2-23` no termina con ninguna) y todas encuentran las mismas
soluciones. Sobre las 16: `q2kn` / E 0,946 en celdas y 0,987 en tiempo; `q2pr` / E 0,922 y 1,016; E / SH 0,994.
Los cambios mayores: `Pramanik` (E 2 609 celdas, `q2kn` 1 087, `q2pr` 885) y `Directkin` (1 139, 1 049, 873). En
la familia `Trigexp2` las cinco dan casi lo mismo.

## Lectura

- En instancias reales las cinco variantes resuelven prácticamente lo mismo (212 a 214 de 291). La ventaja de `q2`
  está en celdas y tiempo: 12 % menos de celdas y 16 % menos de tiempo que E en las comunes, 22 % y 26 % en las que
  tardan 1 s o más. Es mucho menor que en las sintéticas (`38-tabla-principal`), como era de esperar: en tres de
  cada cuatro instancias reales la fila de `q2kn` es la de E (`42-grosor-filas`).
- SH y E no se distinguen de S⁺ en este conjunto (0,99 y 1,01), que es lo que reporta el artículo.
- `q2pr` corrige las pérdidas de `q2kn` que vienen de cuadrados y productos (`ex8_4_5bis`, `chem`, `ex8_4_4bis`,
  `chembis`) y pasa de perder en 39 instancias a perder en 30, con 2 % más de tiempo. En `hard` da 0,89 contra 1,06
  de `q2kn`. Para este conjunto `q2pr` es el mejor cierre. La mayor diferencia de la tabla, `hhfair`, es ruido.
- Quedan sin explicar `ex7_2_3` y `harker`: pérdidas estables de 1,5 veces con filas más angostas que las de E. La
  causa no está en el grosor del resto. `ex8_2_4` apunta a las evaluaciones que fallan en cajas enormes.
- En sistemas de ecuaciones la diferencia es chica (5 % menos de celdas, mismo tiempo).
