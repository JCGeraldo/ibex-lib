# Tabla principal: S⁺, SH, E, `q2kn` y `q2pr` a 1800 s (16 de diciembre de 2026)

Los 221 problemas de optimización con las líneas base del artículo de la multiplicación exacta (S⁺ = `splus`, fAF2
con cuadrado de Chebyshev; SH = `sh`; E = `exact`) y dos cierres de `q2`. Un solo binario, el del commit `e4280b04`
(`meta.txt`), P = 8, 1800 s, semilla por omisión. Reemplaza a `29-sh-largo` como tabla frente a las líneas base:
allí se comparaba contra `af2` y contra el `sh` anterior al parche 0019.

| Archivo | Qué es |
|---|---|
| `e1/opt.csv` | Las 1 105 corridas |
| `analisis.py`, `analisis.txt` | Tablas; el argumento es el CSV de `29-sh-largo` |
| `cfg-opt.txt`, `lista-opt.txt`, `ibexopt-splus.sh`, `cola.sh`, `vigia.sh`, `cola.log`, `meta.txt` | Configuración y cola |

**Tres corridas.** El barrido corrió de 00:37 a 07:50, se detuvo a pedido (`vigia.sh`) y se reanudó de 15:09 a
17:52 (`e1/opt.csv`). En la primera tanda quedaron Ibex, `synq` y 47 `fqf`; en la segunda, 7 `fqf` de 20 variables,
`synt` y `synl`. Esa segunda tanda corrió de día, con la máquina en uso, y sus tiempos salieron inflados. Por eso
`synt` y `synl` se repitieron esa noche, de 22:34 a 23:17, con el mismo binario y la misma configuración
(`e2/opt.csv`, `cola2.sh`): las celdas son las mismas en todas las corridas resueltas en ambas, los tiempos son
entre 11 y 16 % menores, y `splus` resuelve una `synt` más. Las tablas de abajo usan `e2` para `synt` y `synl`;
`analisis_solo_dia.txt` es el análisis con solo `e1` (`python3 analisis.py --dia`). Las 7 `fqf` de la segunda tanda
no se repitieron: no las resuelve ninguna variante. Durante la repetición hubo un proceso más en la máquina (la
validación de un conversor), además de los 8 del barrido.

## Resultados

| | S⁺ | SH | E | `q2kn` | `q2pr` |
|---|---:|---:|---:|---:|---:|
| Resueltas, de 221 | 179 | 194 | 194 | 203 | 203 |
| `fqf` (54) | 41 | 41 | 41 | 42 | 42 |
| Ibex (41) | 35 | 34 | 34 | 35 | 35 |
| `synl` (24) | 24 | 24 | 24 | 24 | 24 |
| `synq` (78) | 57 | 71 | 71 | 78 | 78 |
| `synt` (24) | 22 | 24 | 24 | 24 | 24 |
| Dentro de 30 s | 141 | 149 | 149 | 187 | 185 |
| Dentro de 300 s | 161 | 177 | 177 | 202 | 202 |
| Dentro de 900 s | 172 | 187 | 187 | 203 | 203 |
| Horas de CPU | 24,9 | 16,6 | 16,5 | 8,7 | 8,7 |

Sin inconsistencias de óptimo. Ninguna variante resuelve 18: 12 `fqf` de 20 variables, `3pk-borne`, `ex6_2_6`,
`mistake`, `s365mod`, `like` y `like-1` (estas dos terminan sin alcanzar la precisión con todas). `alkyl` termina sin
alcanzar la precisión con `sh` y `exact` (1,004·10⁻⁶ relativa).

**Sobre las 178 que resuelven las cinco** (celdas / tiempo, media geométrica):

| | Todas | `fqf` (41) | Ibex (34) | `synl` (24) | `synq` (57) | `synt` (22) |
|---|---:|---:|---:|---:|---:|---:|
| `sh` / `splus` | 0,513 / 0,547 | 1,000 | 0,942 | 0,539 | 0,208 | 0,564 |
| `exact` / `sh` | 0,983 / 0,971 | 1,000 | 0,996 | 0,981 | 0,993 | 0,912 |
| `q2kn` / `splus` | 0,172 / 0,188 | 0,474 | 0,729 | 0,370 | 0,017 | 0,479 |
| `q2kn` / `sh` | 0,336 / 0,343 | 0,474 | 0,774 | 0,686 | 0,083 | 0,849 |
| `q2kn` / `exact` | 0,342 / 0,353 | 0,474 | 0,777 | 0,700 | 0,083 | 0,931 |
| `q2pr` / `exact` | 0,338 / 0,373 | 0,474 | 0,750 | 0,693 | 0,082 | 0,943 |
| `q2pr` / `q2kn` | 0,989 / 1,056 | 1,000 | 0,966 | 0,991 | 0,987 | 1,013 |

En las 38 en que alguna variante tarda 30 s o más: `q2kn` / `exact` = 0,099 / 0,101 (`synq` 0,013; `fqf` 0,140;
`synl` 0,256; `synt` 0,702; Ibex 0,962).

**`q2kn` frente a E, sobre las 194 que resuelven ambas:** celdas 0,251, tiempo 0,255; gana en 135, empata en 40 y
pierde en 19; `q2kn` resuelve además 9 que E no (7 `synq`, 1 `fqf`, `alkyl`). Tiempo por celda 0,913. Donde más
pierde: `chem` y `chem-1` (112 666 contra 63 196), `chembis`, `ex8_4_4bis` (17 368 contra 10 294), `synt_n05_d50_s1`.

**`q2pr` frente a `q2kn`, sobre las 203:** celdas 0,982, tiempo 1,054. Recupera `chem` (64 828), `chembis` (39 414) y
`ex8_4_4bis` (9 586). `bearing` sube de 9 706 a 33 234, que es ruido (`37-simbolo-cuadrado/bearing-holguras.txt`).

**E frente a SH, sobre las 194:** celdas 0,983; en `synt` 0,910 (gana en 13, pierde en 2); en el resto, entre 0,98 y
1,00.

**Frente a `29-sh-largo`:** `q2kn` da las mismas celdas en las 203. `splus` resuelve 179 y `af2` resolvía 180: la
diferencia es `synt_n10_d90_s2`, que `af2` terminaba en 1 783 s. `sh` cambia en 68 de 194 (media geométrica
0,990), por el parche 0019. `splus` difiere de `af2` en `ex8_4_4bis`, `himmel16` y `bearing`.

## Lectura

- Con las líneas base del artículo la conclusión no cambia: `q2kn` resuelve 203 contra 194 de E y SH y 179 de S⁺, y
  en las comunes usa un tercio de las celdas y del tiempo de E (un cuarto si se cuentan las 194 que resuelven
  ambas).
- La ventaja está en `synq` (0,08) y `fqf` (0,47); en Ibex es 0,78, en `synl` 0,70 y en `synt` 0,93, donde E casi
  alcanza a `q2kn`.
- E y SH son equivalentes salvo en `synt`, donde E usa 9 a 11 % menos de celdas.
- `q2pr` cuesta 5 a 6 % más de tiempo que `q2kn` y solo cambia el resultado en las instancias con productos o cuadrados
  de la expresión; como cierre por omisión sigue siendo preferible `q2kn`.
- Las cifras por instancia de `alkyl`, `alkylbis`, `bearing` y `launch` son una muestra del ruido
  (`34-lineas-base`, `36-ruido-q2pr`).
