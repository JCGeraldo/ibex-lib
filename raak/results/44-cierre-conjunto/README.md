# Cierre conjunto de un cuadrado con su término lineal (17 de diciembre de 2026, experimental)

**Retirado el 22 de diciembre de 2026.** Las dos opciones se sacaron del código: mejoran los rangos y no las filas
del LP. Para reproducir esta carpeta (incluido `test_sqlin.cpp`, que ya no compila con la cabecera actual) usar el
commit `f7a370f2`.

Dos opciones nuevas, apagadas por omisión, para el caso en que E gana a `q2` en los rangos: cuadrados de
operandos cuya parte cuadrática domina, como (x₁² − x₂)² en la caja grande de Colville y Dixon. Diseño y prueba de
validez en `q2/doc/DISENO_RIGOR.md`, sección 8.5. **Queda por decidir si se activan, si se dejan como opción o si
se sacan.** No hay corridas con el solver: la máquina estaba ocupada con el barrido nocturno.

| Variable | Qué hace |
|---|---|
| `Q2_SQ_LIN=1` | En el cierre, une cada cuadrado (uᵀz)² con el término lineal de su símbolo dominante y acota los dos juntos |
| `Q2_SQ_SYM=2` | Antes de elevar al cuadrado un operando cuya parte cuadrática domina a la lineal, lo reduce a una forma afín con un símbolo de error (como una forma reducida), para que ese término lineal quede en el símbolo del cuadrado |
| `Q2_SQ_SYM=3` | Lo mismo, siempre (solo para medir) |

| Archivo | Qué es |
|---|---|
| `funciones.txt` | Las nueve funciones de Skalna y Hladík con cuatro combinaciones (`../41-funciones-sh/comparar.py`) |
| `comparar_filas.py`, `comparar_filas.txt`, `correr_filas.sh` | Grosor de las filas del LP en las 512 rutas de `../42-grosor-filas`, contra el comportamiento por omisión |
| `test_sqlin.cpp`, `test_sqlin.txt` | Prueba de la cota conjunta contra precisión cuádruple y contra muestreo |
| `contencion.sh`, `contencion.txt` | `test_q2_contencion` con las tres combinaciones |

Binarios y tablas de filas completas: `~/ibex-local/results/cierre-conjunto-20261217` (fuera del repositorio).

## Resultados

**Por omisión no cambia nada.** Con el código nuevo y sin las variables, la salida de `filas` sobre las 512 rutas
es idéntica byte a byte a `../42-grosor-filas/filas.tsv.gz`.

**Rangos** (sobrestimación en %, caja inicial, potencias como productos; `q2kn`, `q2sq` y `q2pr` dan lo mismo
salvo donde se indica):

| Función | E | Por omisión | `Q2_SQ_LIN=1` | más `Q2_SQ_SYM=2` |
|---|---:|---:|---:|---:|
| Beale | 48,8 | 1,2 | 1,2 (`q2sq` 1,1) | 0,4 |
| Booth | 19,9 | 19,9 | 19,9 (`q2sq` 14,7) | 19,9 (`q2sq` 14,7) |
| Colville | 13,6 | 22,4 | 22,4 | 13,6 |
| Dixon (n = 5) | 13,6 | 22,4 | 21,8 | 13,5 |
| Goldstein-Price | 98,1 | 98,8 | 98,8 | 98,8 |
| Leon | 24,4 | 24,4 | 22,4 | 22,4 |
| Matyas | 32,4 | 0,0 | 0,0 | 0,0 |
| Rosenbrock (n = 4) | 32,3 | 32,3 | 28,1 | 28,1 |
| Camel de seis jorobas | 39,9 | 52,6 (`q2pr` 46,9) | igual | igual |

Con las dos opciones `q2` iguala o mejora a E en siete de las nueve. Quedan Goldstein-Price (98,8 contra 98,1,
las dos cotas inservibles) y el camel escrito con productos (con `^` da 30,7). Con `Q2_SQ_SYM=2` los cierres con bloques producto llegan a 0,0 en Colville y Dixon (`q2full`) y a 7,9
en Colville (`q2pc`): el cuadrado de una forma afín cuyo rango contiene al cero se acota exacto. `Q2_SQ_SYM=3`
empeora Rosenbrock con `q2kn` (35,0).

**Filas del LP** (435 instancias con filas comparables, 33 581 filas):

| | Filas más angostas | Instancias | Filas más gruesas | Mayor cambio |
|---|---:|---:|---:|---|
| `Q2_SQ_LIN=1`, `q2kn` | 119 | 11 | 0 | `schaffer` 0,993 |
| `Q2_SQ_LIN=1`, `q2pr` | 31 | 4 | 0 | `polak6` 0,993 |
| más `Q2_SQ_SYM=2`, `q2kn` | 149 | 17 | 8 | `dixchlng` 0,989 |
| más `Q2_SQ_SYM=2`, `q2pr` | 69 | 11 | 4 | `dixchlng` 0,979, `rosenbrock10` 0,982 |

Las filas más gruesas son de `eigencco` a 20 bisecciones (hasta 0,5 %, en filas de grosor 10⁵⁰) y diferencias de
redondeo. El conteo de instancias más angostas, iguales o más gruesas que E no cambia.

**Validez.** `sq_lin_J`: 200 000 casos, sin fallas, holgura relativa menor que 10⁻¹⁵. Cotas con bloques: 20 000
matrices, sin fallas, nunca peor que sin el cierre conjunto. Contención: 450 corridas (48 problemas con los cierres
1, 4 y 5, y `q2_funciones.bch` con los seis, por tres combinaciones), todas sin fallas.

## Lectura

- El mecanismo por el que E gana en Colville y Dixon queda identificado y se puede igualar: E liga el error del
  operando con su cuadrado; `q2` guardaba 2C_x q̂ exacto en la matriz y perdía ese lazo.
- Sirve para la tabla de rangos, no para el solver: la dominancia de la parte cuadrática se da en cajas grandes y
  en el árbol casi nunca. En las filas del LP el cambio es de 0,2 % de las filas.
- En los rangos, parte de la ganancia de `Q2_SQ_LIN` (Booth, Leon, Rosenbrock) viene de unir el cuadrado con el
  término lineal de una variable; en la fila del LP ese término queda fuera del resto y no se aprovecha.
- Falta medir celdas y tiempo con el solver antes de decidir.
