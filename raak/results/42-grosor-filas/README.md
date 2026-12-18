# Grosor de la fila por restricción, con cada aritmética (16 de diciembre de 2026)

Medición estática, fuera del solver: para cada función de cada problema (objetivo y restricciones) se calcula la
fila f(x) ∈ c + aᵀt + [L, U] con S, SH, E y con los cierres `q2`, `q2kn` y `q2pr`, en la caja inicial y en subcajas
a 5, 10 y 20 bisecciones al azar. El grosor U − L es la distancia entre los dos hiperplanos, la medida de calidad
de la relajación que usa el artículo de la multiplicación exacta. Sirve para ver dónde gana y dónde pierde `q2`
sin el ruido de la búsqueda.

| Archivo | Qué es |
|---|---|
| `filas.cpp`, `correr.sh`, `lista.txt` | El programa y las 512 rutas: nuestros 221 problemas y las 291 instancias del artículo (41 están en los dos) |
| `filas.tsv.gz` | Grosor por instancia, función, profundidad y aritmética |
| `resumen.py`, `resumen.txt` | Tablas |
| `operadores/` | 23 funciones chicas, una por operador o combinación, y `tabla.txt` |

Quedan fuera las filas en que el grosor es solo redondeo (funciones lineales, o grosor menor que 10⁻⁹ de la
magnitud de la función) y las que alguna aritmética no puede evaluar (cajas no acotadas, operadores no soportados).
Quedan 435 instancias con al menos una fila comparable.

## Resultados

Grosor dividido por el de E, media geométrica de las filas de cada instancia, y mediana entre instancias:

| Conjunto | Instancias | S | SH | `q2` | `q2kn` | `q2pr` |
|---|---:|---:|---:|---:|---:|---:|
| `fqf` | 54 | 1,000 | 1,000 | 1,000 | 0,838 | 0,838 |
| `synq` | 78 | 1,514 | 1,000 | 0,709 | 0,626 | 0,597 |
| `synl` | 24 | 1,330 | 1,000 | 0,787 | 0,727 | 0,725 |
| `synt` | 24 | 1,235 | 1,022 | 1,020 | 1,002 | 0,967 |
| Ibex (nuestras 41) | 41 | 1,031 | 1,000 | 1,000 | 1,000 | 1,000 |
| Artículo (reales) | 214 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |

Instancias según el cociente con E (más angosta: menos de 0,95; más gruesa: más de 1,05):

| | `q2kn` más angosta | igual | más gruesa | `q2pr` más angosta | igual | más gruesa |
|---|---:|---:|---:|---:|---:|---:|
| `fqf` (54) | 36 | 18 | 0 | 36 | 18 | 0 |
| `synq` (78) | 78 | 0 | 0 | 78 | 0 | 0 |
| `synl` (24) | 21 | 2 | 1 | 21 | 3 | 0 |
| `synt` (24) | 6 | 16 | 2 | 9 | 15 | 0 |
| Ibex (41) | 10 | 23 | 8 | 10 | 27 | 4 |
| Artículo (214) | 45 | 156 | 13 | 48 | 159 | 7 |

- En las reales la mediana es 1,000: en tres de cada cuatro instancias la fila de `q2kn` es la misma que la de E.
- La ventaja crece al bajar: sobre todas las instancias, `q2kn` / E en media geométrica es 0,85 en la caja inicial
  y 0,38 a 20 bisecciones. Esa media está inflada por unas pocas instancias con cociente casi nulo (`exp40`,
  `ex8_1_6bis`, `hs070`, `cresc4`); las medianas y los conteos son más representativos.
- **Donde `q2kn` queda más gruesa que E** (reales, más de 5 %): `modele_opti` (2,97), `schaffer` (1,93),
  `griewank` (1,52), `hs107` (1,36), `orthrege` (1,32), `schwefel5` (1,23), `3pk-borne` (1,22), `schwefel5-abs`,
  `chembis`, `odfits`, `ex14_1_8`, `like`, `rastrigin`, `hs111`, entre otras. `q2pr` corrige las que son productos
  (`3pk-borne`, `chembis`, `odfits`, `ex14_1_8`, `hs111`) y no las de funciones trigonométricas.
- **Donde gana más:** `pentagon` (0,15), `ex6_2_6` y `ex6_2_8` (0,57), `ex2_1_9bis`, `hs114`, la familia `dualc`,
  `meanvar`, `srcpm`.

**Por operador** (`operadores/tabla.txt`). Con una sola función (sin, cos, exp, ln, sqrt, 1/x, abs, potencias) la
fila de `q2` y la de E tienen el mismo grosor; con x³ `q2` es más angosta (0,78). La diferencia aparece en los
productos de una variable por una función de esa misma variable:

| Función | Caja | E | `q2kn` | `q2pr` |
|---|---|---:|---:|---:|
| x·sin(x) | [0,5; 2] | 0,590 | 0,671 | 0,590 |
| x·sin(√√(x²)) (la de `schwefel5`) | [−500; 500] | 1 000 | 1 398 | 1 398 |

**Fila por fila en las familias cuadráticas** (17 de diciembre). En `synq` y `fqf` las funciones son sumas de
productos de factores afines, el caso en que la fila de la forma de grado 2 con los productos como bloques debe
estar contenida en la de E. Se cumple: con `q2pr` ninguna de las 3 648 filas de `synq` ni de las 864 de `fqf` es más
gruesa que la de E. Con `q2kn` sí lo son 1 772 de las 3 648 de `synq` (hasta 1,52 veces), aunque la media por
instancia lo favorece (0,626): el k-nomial gana en las filas con muchos productos que comparten monomios y pierde en
las de pocos productos, donde E tiene el rango exacto de cada uno. En `fqf` ninguna fila de `q2kn` es más gruesa.

**Corrección del 17 de diciembre (tarde).** La explicación de `schwefel5` que da esta página más abajo es
incorrecta. La pérdida no viene del producto x·g(x) sino de la función de dominio ancho: sin(√√(x²)) sola ya da una
fila de 2,80 con `q2` contra 2 con E. Ver `49-productos-funciones` y la sección 8.7 del diseño. Lo dicho sobre
x·sin(x) y sobre `hs111` sí es correcto.

## Lectura

- En las instancias reales la relajación de `q2kn` casi siempre es la de E; gana donde hay productos de formas
  compuestas y pierde en pocos casos identificables.
- Las pérdidas no vienen de las funciones, que se linealizan igual, sino de **productos de una variable por una
  función de esa variable**. E acota ese producto con su rango exacto; el k-nomial lo acota término a término.
  `q2pr` lo corrige cuando el factor es afín más un error, y no cuando el factor arrastra una parte cuadrática
  (como √(x²)), porque entonces el producto manda el resto a un símbolo nuevo y se pierde la correlación.
- Esto explica `hs111` (productos; `q2pr` lo iguala a E) y la familia `schwefel5`.
- Es una medida de la relajación, no de las celdas.
