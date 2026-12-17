# IbexOpt por omisión y relajación combinada frente a `q2kn` (17 de diciembre de 2026)

Los 221 problemas a 120 s con cinco relajaciones: la de IbexOpt por omisión (`xn`, XTaylor), XTaylor más la fila
afín de fAF2, de E o de `q2kn` (`compo_af2`, `compo_exact`, `compo_q2kn`), y la fila de `q2kn` sola (`art_q2kn`,
que es la configuración de los demás barridos). Binario de las fuentes de `e4280b04`, P = 8.

| Archivo | Qué es |
|---|---|
| `e4/opt.csv` | Las 1 105 corridas |
| `analisis.py`, `analisis.txt` | Resumen (`python3 analisis.py e4/opt.csv [referencia]`) |
| `cfg-lr.txt`, `lista-opt.txt`, `barrido_lr.py`, `cola3.sh` | Configuración y cola |

Corrió de 04:29 a 05:46. Hasta las 05:26 hubo en la máquina entre uno y tres procesos más, de prioridad baja
(mediciones de `46-pendiente-funciones`): los tiempos pueden estar algo inflados, por igual para las cinco
configuraciones, que corren intercaladas por instancia. Las celdas no dependen de eso.

## Resultados

| | `xn` | `compo_af2` | `compo_exact` | `compo_q2kn` | `art_q2kn` |
|---|---:|---:|---:|---:|---:|
| Resueltas, de 221 | 141 | 147 | 162 | 192 | 195 |
| `fqf` (54) | 32 | 34 | 34 | 37 | 39 |
| Ibex (41) | 30 | 31 | 31 | 33 | 33 |
| `synq` (78) | 42 | 43 | 54 | 78 | 78 |
| `synt` (24) | 17 | 19 | 20 | 20 | 21 |
| `synl` (24) | 20 | 20 | 23 | 24 | 24 |
| Horas de CPU | 2,84 | 2,70 | 2,34 | 1,21 | 1,08 |
| Celdas / tiempo frente a `xn`, 141 comunes | 1 | 0,602 / 0,716 | 0,380 / 0,470 | 0,191 / 0,241 | 0,199 / 0,185 |

Sin inconsistencias de óptimo. `ex6_2_6` termina sin alcanzar la precisión con `compo_q2kn`.

Por conjunto, frente a `xn` y sobre las que resuelven ambas (celdas / tiempo):

| | `compo_exact` | `compo_q2kn` | `art_q2kn` |
|---|---:|---:|---:|
| `fqf` (32) | 0,492 / 0,514 | 0,323 / 0,333 | 0,356 / 0,279 |
| Ibex (30) | 0,367 / 0,469 | 0,321 / 0,415 | 0,321 / 0,305 |
| `synq` (42) | 0,240 / 0,343 | 0,039 / 0,061 | 0,040 / 0,045 |
| `synt` (17) | 0,511 / 0,655 | 0,487 / 0,577 | 0,502 / 0,417 |
| `synl` (20) | 0,538 / 0,599 | 0,464 / 0,554 | 0,511 / 0,442 |

`compo_q2kn` frente a `compo_exact`, sobre las 162 que resuelven ambas: 0,392 de las celdas y 0,397 del tiempo, y
resuelve 30 más. `art_q2kn` frente a `compo_q2kn`, sobre las 192: 1,036 en celdas y 0,683 en tiempo, y resuelve 3
más.

## Lectura

- Frente a IbexOpt por omisión, la fila de `q2kn` resuelve 195 contra 141 a 120 s y usa un quinto de las celdas y
  del tiempo en las comunes. También en las 30 instancias de Ibex: un tercio de las celdas y del tiempo.
- Sumar XTaylor a la fila de `q2kn` no aporta: casi las mismas celdas (4 % menos) y 46 % más de tiempo. La fila sola
  es la mejor configuración.
- La ventaja de `q2kn` sobre E se mantiene cuando las dos van con XTaylor (0,39 en celdas).
