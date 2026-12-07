# Barrido largo de los cuatro cierres de `q2` (4 de diciembre de 2026)

Los cuatro cierres de las formas de grado 2 (`q2`, `q2kn`, `q2pc`, `q2full`), versión rigurosa, sobre los 221
problemas de optimización a 1800 s y los 17 sistemas a 900 s. Una sesión, 8 procesos, semilla por omisión (42),
binario congelado el 3 de diciembre (md5 en `meta.txt`). La pregunta: a 30 s `q2kn` resolvía más que los cierres
por bloques (`27-rigor-q2pc`); ¿se mantiene con límites largos?

| Archivo | Qué es |
|---|---|
| `e1/opt.csv`, `e1/csp.csv` | Una fila por (instancia, cierre): estado, celdas, cotas, tiempo |
| `analisis.py`, `analisis.txt` | Análisis y su salida completa |
| `cfg-*.txt`, `lista-*.txt`, `cola.sh`, `cola.log`, `meta.txt` | Configuración, instancias, cola y entorno |

## Resultados

**Alcance.** Con límite largo, `q2`, `q2kn` y `q2pc` resuelven exactamente las mismas 203 instancias; `q2full`
199 (pierde cuatro `synt` de n = 10). Ninguna inconsistencia de óptimos. `like` y `like-1` dan ERROR, como siempre.

| Resueltas de 221 dentro de | `q2` | `q2kn` | `q2pc` | `q2full` |
|---|---|---|---|---|
| 30 s | 183 | 185 | 178 | 170 |
| 300 s | 198 | 202 | 198 | 192 |
| 900 s | 201 | 203 | 202 | 198 |
| 1800 s | 203 | 203 | 203 | 199 |

Las 16 que no resuelve ninguno de los tres primeros: 12 `fqf` de n = 20 (densidad 100 %, y densidad 30 % con
diagonal positiva) y `3pk-borne`, `ex6_2_6`, `mistake` y `s365mod`.

**Entre cierres** (media geométrica sobre las instancias que resuelven los dos; celdas / tiempo):

| Familia | `q2kn` / `q2` | `q2pc` / `q2kn` | `q2full` / `q2kn` |
|---|---|---|---|
| todas | 0,746 / 0,810 | 1,014 / 1,481 | 0,887 / 2,649 |
| Ibex | 0,944 / 0,999 | 1,303 / 1,632 | 1,232 / 2,147 |
| `synq` | 0,621 / 0,702 | 0,957 / 1,751 | 0,818 / 2,515 |
| `fqf` | 0,651 / 0,657 | 0,947 / 1,099 | 0,807 / 1,415 |
| `synl` | 0,951 / 0,981 | 0,967 / 1,408 | 0,902 / 6,167 |
| `synt` | 0,958 / 1,130 | 1,006 / 1,324 | 0,818 / 6,329 |
| de al menos 30 s | 0,510 / 0,576 (20) | 1,078 / 1,721 (25) | 0,776 / 5,327 (30) |

- **`q2kn` frente a `q2`:** 25 % menos de celdas y 19 % menos de tiempo; en las instancias de al menos 30 s, la
  mitad de las celdas y 0,58 del tiempo. La ganancia está en las familias cuadráticas (`fqf`, `synq`); en Ibex,
  `synl` y `synt` es de un 5 % en celdas y nula en tiempo.
- **`q2pc` frente a `q2kn`:** no baja las celdas (1,014; 0,963 sin `alkyl` y `alkylbis`, que son bimodales:
  58 → 14 066 y 90 → 11 988) y en las instancias de al menos 30 s las sube (1,078). Cuesta 1,5 veces el tiempo y
  1,6 veces por celda (3,2 en `synq`). En las 16 que nadie resuelve, `q2kn` termina con mejor cota inferior en 13
  y `q2pc` en 1.
- **`q2full` frente a `q2kn`:** 11 % menos de celdas (20 % en las de al menos 1 s), pero 2,6 veces el tiempo y
  5 veces por celda. En `synl` y `synt` el costo por celda se multiplica por 27 y 34: los símbolos de error de las
  funciones agrandan la matriz y la búsqueda en triples.
- **CPU total** (h): `q2` 9,6, `q2kn` 8,8, `q2pc` 9,3, `q2full` 12,0; 8 h de cada uno son las 16 que agotan el
  tiempo.

**Sistemas** (17, 900 s). Mismas soluciones en todos los que terminan. `q2kn` / `q2`: celdas 0,936, tiempo 1,03.
`q2pc` / `q2kn`: celdas 1,018, tiempo 1,41. `q2full` / `q2kn`: celdas 1,004, tiempo 2,08, y agota el tiempo en
`Trigexp2-21`, que los otros tres terminan. `Dietmaier`: 54 soluciones con los cuatro; solo `q2full` las valida
todas.

## Conclusiones

1. La diferencia de resueltas a 30 s era de velocidad, no de alcance: a 1800 s los tres primeros cierres llegan al
   mismo conjunto. `q2kn` llega antes (203 ya a 900 s).
2. `q2kn` es el mejor cierre de los cuatro en estas instancias: menos celdas que `q2`, y más rápido que los dos
   cierres por bloques.
3. Los bloques producto no pagan sobre el k-nomial: `q2pc` no reduce el árbol y `q2full` lo reduce menos de lo
   que cuesta.
4. Lo que falta resolver son formas cuadráticas densas de 20 variables; ahí ninguno de los cierres alcanza.

## Notas

- Las celdas de `alkyl`, `alkylbis` y `bearing` suben con una cota más ajustada (`q2pc`, `q2full`). Son las
  instancias ya identificadas como sensibles a perturbaciones de la fila (`26-rigor-q2`); no se leen como efecto
  del cierre.
- `af2` y `sh` no entran en esta sesión. Su comparación a 1800 s con `q2kn` está en la corrida siguiente
  (`~/ibex-local/results/q2-sh-largo-20261204`, lanzada al terminar esta).
- Duración: 5 h 13 min la optimización y 30 min los sistemas.
