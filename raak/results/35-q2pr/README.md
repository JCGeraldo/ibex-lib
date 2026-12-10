# Cierre `q2pr`: los productos de la expresión además de los cuadrados (10 de diciembre de 2026)

En la familia `chem` `sh` usa la mitad de las celdas de `q2kn`, y `q2pc` lo iguala (`34-lineas-base`, `28-barrido-
largo-q2`): falta el rango exacto de cada producto, que los bloques k-nomiales no dan. El cierre nuevo
`--arith=q2pr` recuerda los productos de la expresión, como `q2sq` recuerda los cuadrados, y acota cada uno con el
rango exacto de Skalna y Hladík, sin la búsqueda de `q2pc`. Su resultado se intersecta con el de `q2kn`. Diseño en
la sección 8.3 de `raak/q2/doc/DISENO_RIGOR.md`; código en `raak/q2/src/ibex_Quad2.h` (`QF::pr`, `Eval::track_pr`,
`mixed_blocks_bound`, `blocks_interval_pr`, `FB_PR`).

| Archivo | Qué es |
|---|---|
| `e1/opt.csv` | `sh`, `q2kn`, `q2sq`, `q2pr` y `q2pc` a 60 s sobre los 221 problemas, P = 8, un solo binario (`meta.txt`) |
| `e2/opt.csv` | `chem`, `chem-1`, `chembis` y `hs088` a 400 s, las mismas cinco variantes |
| `analisis.py`, `analisis.txt` | Comparación; el segundo argumento es el CSV de `34-lineas-base/e3` para comprobar las celdas |
| `contencion_fb5.txt` | `test_q2_contencion` con el cierre nuevo (`fb = 5`) sobre los problemas y los sistemas |
| `cfg-opt.txt`, `lista-*.txt`, `cola.sh`, `cola.log` | Configuración y cola |

El barrido se detuvo a pedido a los 17 minutos y se reanudó dos horas y media después con el mismo binario
(`cola.log`); las corridas ya escritas no se repitieron. Las cinco variantes de una instancia corren seguidas, así
que los cocientes de tiempo son dentro de una misma tanda, salvo en la instancia que estaba en curso al detener.

## Resultados

**Rigor.** `test_q2_contencion` con `fb = 5`, 30 cajas y 10 puntos por caja: 297 corridas sin fallas, 0 con fallas;
los mismos 9 sistemas de 500 a 1000 variables que con los otros cierres no terminan en 120 s.

**Los cierres anteriores no cambian.** `q2kn` y `sh` dan las mismas celdas que en `34-lineas-base` (190 y 161
instancias).

**Familia `chem` y `hs088` (400 s).** Celdas y tiempo:

| | `sh` | `q2kn` | `q2sq` | `q2pr` | `q2pc` |
|---|---:|---:|---:|---:|---:|
| `chem` | 63 196 · 138 s | 112 666 · 222 s | 112 666 · 232 s | 64 828 · 145 s | 62 722 · 142 s |
| `chem-1` | 63 196 · 128 s | 112 666 · 232 s | 112 666 · 230 s | 64 828 · 123 s | 62 722 · 135 s |
| `chembis` | 39 384 · 70 s | 58 334 · 98 s | 58 334 · 93 s | 39 414 · 65 s | 39 404 · 74 s |
| `hs088` | sin precisión | 366 · 133 s | 384 · 208 s | 366 · 160 s | 378 · 93 s |

**Los 221 problemas (60 s).**

| | `sh` | `q2kn` | `q2sq` | `q2pr` | `q2pc` |
|---|---:|---:|---:|---:|---:|
| Resueltas | 161 | 190 | 190 | 191 | 190 |
| Celdas frente a `sh` (160 comunes) | 1 | 0,354 | | 0,351 | 0,351 |
| Tiempo frente a `sh` | 1 | 0,367 | | 0,375 | 0,463 |

`q2pr` frente a `q2kn`, sobre las 190 que resuelven ambas (celdas / tiempo, media geométrica):

| Todas | `fqf` | Ibex | `synl` | `synq` | `synt` |
|---:|---:|---:|---:|---:|---:|
| 0,983 / 1,027 | 1,000 / 0,995 | 0,972 / 1,094 | 0,991 / 0,921 | 0,969 / 1,044 | 1,011 / 1,060 |

- `q2pr` cambia las celdas de `q2kn` en 65 de 189 instancias: baja en 42 y sube en 23. La fila nunca es peor, pero
  el árbol de búsqueda puede salir mayor (`synt_n08_d90_s3` 11 014 → 13 286, `ex8_5_1bis` 1 292 → 1 532).
- La instancia que gana es `chembis`, que `q2kn` no termina en 60 s.
- Costo: 8 % más de tiempo por celda que `q2kn` (instancias de 1 s o más).
- Frente a `q2pc`: las mismas celdas sobre las 160 comunes (0,998) con 0,81 del tiempo; en `fqf` no hay productos
  que recordar y `q2pc`, que los busca, gana ahí en celdas.
- En las 28 que nadie termina, `q2kn` tiene mejor cota al corte en 14 y `q2pr` en 5: pesa el costo por celda.
- Sin inconsistencias de óptimo.

## Lectura

- El cierre hace lo que se buscaba: en la familia `chem` deja a las formas de grado 2 al nivel de `sh` (64 828
  celdas contra 63 196) y conserva el arreglo de `ex8_4_4bis` (9 828; `q2sq` 9 648, `sh` 10 294).
- En el resto del conjunto el efecto es chico y no uniforme: 1,7 % menos de celdas y 2,7 % más de tiempo que
  `q2kn`. No reemplaza a `q2kn` como cierre por omisión con estos números.
- Da las celdas de `q2pc` sin su búsqueda, 19 % más rápido.
- El límite de 64 productos por fila (`Q2_PR_MAX`) contiene el costo en `hs088`: 1,2 veces `q2kn`.
