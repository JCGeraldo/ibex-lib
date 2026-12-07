# `af2`, `sh` y `q2kn` a 1800 s (4 de diciembre de 2026)

La tabla principal frente a `sh`: los 221 problemas de optimización a 1800 s con la aritmética afín por omisión
(`af2`), la multiplicación exacta de Skalna y Hladík (`sh`) y las formas de grado 2 con cierre k-nomial (`q2kn`).
Una sesión, 8 procesos, semilla por omisión (42), un solo binario para las tres (el congelado el 3 de diciembre;
md5 en `meta.txt`). Corrió encadenada detrás de `28-barrido-largo-q2`, de 06:25 a 12:54.

| Archivo | Qué es |
|---|---|
| `e1/opt.csv` | Una fila por (instancia, aritmética): estado, celdas, cotas, tiempo |
| `analisis.py`, `analisis.txt` | Análisis y su salida completa (el segundo argumento es el CSV del barrido 28) |
| `cfg-opt.txt`, `lista-opt.txt`, `cola.sh`, `cola.log`, `meta.txt` | Configuración, instancias, cola y entorno |

## Resultados

Ninguna inconsistencia de óptimos entre las tres. `like` y `like-1` dan ERROR con las tres.

| Resueltas de 221 dentro de | `af2` | `sh` | `q2kn` |
|---|---|---|---|
| 30 s | 140 | 151 | 187 |
| 300 s | 160 | 178 | 202 |
| 900 s | 172 | 188 | 203 |
| 1800 s | 180 | 195 | 203 |

Por familia a 1800 s: `synq` 57, 71 y 78 de 78; `fqf` 41, 41 y 42 de 54; Ibex 35 de 41 las tres; `synl` 24 de 24
las tres; `synt` 23, 24 y 24 de 24. Todo lo que resuelve `af2` lo resuelve `sh`, y todo lo que resuelve `sh` lo
resuelve `q2kn`. CPU total: 24,9 h, 16,7 h y 8,7 h.

**Sobre las 180 instancias que resuelven las tres** (media geométrica; celdas / tiempo):

| Familia | `sh` / `af2` | `q2kn` / `af2` | `q2kn` / `sh` |
|---|---|---|---|
| todas (180) | 0,503 / 0,532 | 0,168 / 0,182 | 0,335 / 0,342 |
| Ibex (35) | 0,842 / 0,901 | 0,625 / 0,654 | 0,742 / 0,726 |
| `synq` (57) | 0,209 / 0,232 | 0,017 / 0,022 | 0,082 / 0,095 |
| `fqf` (41) | 1,000 / 1,004 | 0,474 / 0,433 | 0,474 / 0,432 |
| `synl` (24) | 0,552 / 0,580 | 0,370 / 0,396 | 0,670 / 0,682 |
| `synt` (23) | 0,535 / 0,551 | 0,448 / 0,454 | 0,839 / 0,823 |

**`q2kn` frente a `sh`, sobre las 195 que resuelven las dos:** celdas 0,246 y tiempo 0,247; en `synq` (71) 0,046
y 0,050. En las 44 de al menos 30 s: 0,037 y 0,035. Por instancia, `q2kn` usa menos celdas (más de 5 %) en 137,
empata en 43 y usa más en 15. En las 16 que no resuelve ninguna de las dos, `q2kn` termina con mejor cota inferior
en 13 y `sh` en 1. El tiempo por celda de `q2kn` es 0,91 del de `sh` (instancias de al menos 1 s).

## Lecturas

1. `q2kn` domina a `sh` en alcance y en promedio: resuelve 8 más (7 `synq` de n = 10 y una `fqf` de n = 20) y usa
   un tercio de las celdas y del tiempo en lo que resuelven las tres.
2. La ventaja depende de la familia: enorme en `synq`, la mitad en `fqf`, 26 % en Ibex, 33 % en `synl` y 16 % en
   `synt`.
3. En `fqf` `sh` no aporta nada sobre `af2` (1,000): las instancias están escritas en monomios, y un producto de
   dos variables ya es exacto con `af2`. Toda la ganancia ahí es de la forma completa y su cierre.
4. `sh` gana en instancias concretas. En Ibex `q2kn` usa más celdas que `sh` en 9 de 35:

   | instancia | `af2` | `sh` | `q2kn` |
   |---|---|---|---|
   | `chem`, `chem-1` | 112 836 | 63 196 | 112 666 |
   | `chembis` | 58 306 | 39 388 | 58 334 |
   | `ex8_4_4bis` | 120 168 | 10 294 | 17 368 |
   | `himmel16` | 4 186 | 3 412 | 4 330 |
   | `ex6_1_3` | 7 304 | 5 854 | 6 466 |

   (más `ex14_2_7`, `ex6_1_4` y `ex5_2_2_case3`, con diferencias chicas o ruidosas). En la familia `chem`,
   `q2kn` queda igual que `af2`: las formas de grado 2 no recuperan ahí lo que `sh` gana en cada producto. Queda
   por explicar.

## Notas

- `q2kn` da exactamente las mismas celdas que en `28-barrido-largo-q2` en las 203 que resuelve. Su tiempo en esta
  sesión es 0,90 del de aquella: los tiempos solo se comparan dentro de una sesión.
- `alkylbis` (9 708, 30 378 y 90 celdas) y `bearing` (27 630, 32 788 y 9 706) son de las instancias sensibles a
  perturbaciones de la fila; no se leen como efecto de la aritmética.
- Los cocientes a 300 s de `26-rigor-q2` (`q2kn` / `sh` 0,309 / 0,323 en todas) son coherentes con estos: con más
  tiempo entran instancias más difíciles, donde la ventaja es mayor.
