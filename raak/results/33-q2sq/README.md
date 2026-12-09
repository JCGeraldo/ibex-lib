# Cierre `q2sq`: k-nomial con los cuadrados de la expresión (9 de diciembre de 2026)

`results/32-ex8_4_4bis-intervalos` mostró que `sh` le gana a `q2kn` en `ex8_4_4bis` porque la búsqueda k-nomial
no reconstruye, en la matriz sumada, los 12 cuadrados del objetivo. El cierre nuevo `--arith=q2sq` los recuerda:
cada forma lleva la lista de los cuadrados que vinieron de la expresión y el cierre los usa como bloques, además
de los que encuentra la búsqueda. Su resultado se intersecta con el de `q2kn`. Diseño en la sección 8.2 de
`raak/q2/doc/DISENO_RIGOR.md`; código en `raak/q2/src/ibex_Quad2.h` (`QF::sq`, `Eval::track_sq`,
`knomial_interval_sq`, `FB_SQ`).

| Archivo | Qué es |
|---|---|
| `e1/opt.csv` | `sh`, `q2kn` y `q2sq` a 60 s sobre los 221 problemas, una sesión, P = 8, un solo binario (`meta.txt`) |
| `analisis.py`, `analisis.txt` | Comparación; el segundo argumento es el CSV de `29-sh-largo` para comprobar las celdas |
| `contencion_fb4.txt` | `test_q2_contencion` con el cierre nuevo (`fb = 4`) sobre los problemas y los sistemas |
| `cfg-opt.txt`, `lista-opt.txt`, `cola.sh`, `cola.log` | Configuración y cola del barrido (20 min) |

Las filas del objetivo de `ex8_4_4bis` con el cierre nuevo están en `32-ex8_4_4bis-intervalos/con-q2sq/`.

## Resultados

**Rigor.** `test_q2_contencion` con `fb = 4`, 30 cajas y 10 puntos por caja: 297 corridas sin fallas, 0 con fallas;
9 sistemas de 500 a 1000 variables no terminan en 120 s. En `q2_funciones.bch`, 3,6 millones de comprobaciones sin
fallas.

**Los cierres anteriores no cambian.** Con el binario nuevo, `q2kn` da las mismas celdas que en `29-sh-largo` en
las 190 instancias que resuelve en 60 s, y `sh` en sus 161.

**`ex8_4_4bis`** (corrida suelta, las tres en paralelo):

| | Celdas | Tiempo (s) |
|---|---:|---:|
| `sh` | 10 294 | 4,85 |
| `q2kn` | 17 368 | 13,62 |
| `q2sq` | 9 648 | 10,66 |

Hueco inferior de la fila del objetivo (f(centro) − cota de la fila en el centro) en cajas alrededor del óptimo:

| Escala | `sh` | `q2kn` | `q2sq` |
|---|---:|---:|---:|
| 1 (caja inicial) | 1,72 | 30,3 | 27,9 |
| 0,1 | 0,00587 | 0,0550 | 0,0206 |
| 0,03 | 0,000525 | 0,00359 | 0,000649 |
| 0,01 | 5,82e-05 | 3,57e-04 | 3,44e-05 |
| 0,003 | 5,24e-06 | 3,08e-05 | 1,91e-06 |

**Barrido de 60 s, 221 problemas.**

| | `sh` | `q2kn` | `q2sq` |
|---|---:|---:|---:|
| Resueltas | 161 | 190 | 190 |
| Celdas frente a `sh` (161 comunes) | 1 | 0,353 | 0,351 |
| Tiempo frente a `sh` | 1 | 0,368 | 0,370 |

- `q2sq` cambia las celdas de `q2kn` en 2 de las 190 instancias que resuelven ambas: `ex8_4_4bis` (17 368 → 9 648)
  y `himmel16` (4 330 → 4 072; `sh` usa 3 412). En las otras 188 son idénticas.
- Costo: 1,3 % más de tiempo por celda en promedio (1,8 % sobre las que resuelven las tres).
- En las 29 que ninguna termina, las cotas inferiores difieren en menos de 1,2 % y en las dos direcciones: es el
  punto de corte a los 60 s, no la fila (en `fqf` no hay cuadrados que recordar).
- Sin inconsistencias de óptimo.

## Lectura

- El cierre arregla el caso para el que se hizo: en `ex8_4_4bis` pasa a usar menos celdas que `sh` (0,94), aunque
  sigue costando 2,2 veces su tiempo por la evaluación de las formas.
- Su alcance en este conjunto es angosto: solo dos instancias tienen cuadrados de expresiones compuestas que la
  búsqueda no encontraba. En las familias sintéticas los productos no son cuadrados.
- Queda sin tocar la pérdida por cuadrado en cajas grandes (27,9 contra 1,7 en la caja inicial): es el segundo
  cambio propuesto en `32-ex8_4_4bis-intervalos`, crear el símbolo de error antes de elevar al cuadrado.
- La misma idea vale para los productos de la expresión (bloques (uᵀz)(vᵀz) conocidos, cerrados con el rango de
  Skalna y Hladík, sin la búsqueda de `q2pc`). No está hecho.
