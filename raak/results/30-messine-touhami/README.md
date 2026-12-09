# Comparación con la forma cuadrática general de Messine y Touhami (8 de diciembre de 2026)

Frédéric Messine y Ahmed Touhami, «A General Reliable Quadratic Form: An Extension of Affine Arithmetic»,
*Reliable Computing* 12 (2006), 171–192. Su forma cuadrática general (GQF) es la misma representación que `q2`:
constante, parte lineal, matriz completa de productos de símbolos y términos de error. Aquí se implementa su
regla tal como está publicada y se compara, sobre sus propios ejemplos y funciones de prueba, con los cuatro
cierres de `q2`.

| Archivo | Qué es |
|---|---|
| `gqf.py` | La GQF de la sección 3 del artículo (versión real, en dobles): suma, producto con sus cuatro clases de error y conversión a intervalo |
| `funcs.py` | Los tres ejemplos de la sección 4 y las diez funciones de la tabla 1, con sus cajas; genera los `.bch` |
| `q2box.cpp` | Intervalo de nuestras formas para el objetivo de un `.bch`, con los cuatro cierres |
| `comparar.py`, `comparar.txt` | La comparación y su salida completa |

Para repetir (con la compilación de `raak/q2/scripts/build.sh` en `~/ibex-q2`):

```
export PKG_CONFIG_PATH=$HOME/ibex-q2/prefix/share/pkgconfig:$HOME/ibex-q2/prefix/lib/pkgconfig
g++ -std=gnu++11 -O2 -msse3 -frounding-math -I../../q2/src q2box.cpp $(pkg-config --cflags ibex-affine ibex) -o q2box $(pkg-config --libs ibex-affine ibex)
python3 funcs.py && python3 comparar.py
```

## Validación de `gqf.py`

| Ejemplo del artículo | Publicado | `gqf.py` |
|---|---|---|
| Ejemplo 4.1, x₁²x₂ − x₁x₂² en [−1, 3]² | [−24, 24] | [−24, 24] |
| Proposición 4.4, cuadrática de 4 variables | [−92,171; 157,311] | [−92,170; 157,310] |
| Cuadrática aleatoria de 6 variables | [−797,6; 722,8] | [−813,5; 738,8] |

El tercero difiere en un 2 % a cada lado. La extensión natural con los mismos datos impresos da
[−1180,4; 1094,0] contra [−1181,1; 1094,5] publicado, así que los datos están bien transcritos; no se encontró
la causa. El segundo solo se reproduce si los cruces aᵢⱼ y aⱼᵢ **no** se fusionan: fusionándolos da
[−71,11; 136,25].

Dos puntos de la regla del producto están incompletos en el texto impreso (el error simétrico por una constante
y por la diagonal) y se completaron de la única forma válida. No intervienen en los tres ejemplos.

## Diferencias del algoritmo

| | Messine y Touhami 2006 | `q2` |
|---|---|---|
| Matriz | Completa y no simétrica; aᵢⱼ y aⱼᵢ se acotan por separado | Una entrada por par: los dos cruces se suman antes de acotar |
| Errores | Tres términos fijos (positivo, negativo, simétrico) | Un símbolo nuevo por error, que sigue en la matriz, más la cota g del redondeo |
| Resto de un producto (grados 3 y 4) | Monomio a monomio, Σ\|bᵢ\|\|aₖₗ\| | Tras centrar la parte cuadrática: ‖a‖·r, con r el radio de su rango |
| Cierre | Lineal, cruces y cuadrados por separado | Cada símbolo con su lineal y su cuadrado, exacto; y los cierres estructurados |
| Potencias y funciones | Solo productos | xᵏ (k ≥ 3), exp, log, sqrt, sin, cos, abs y 1/x como funciones linealizadas |
| Rigor | Cada coeficiente es un intervalo | Dobles más g, y redondeo dirigido en los cierres |
| Uso | Función de inclusión en ramificación y acotación sin restricciones | Fila de un LP y contracción por nodo en IBEX |

## Resultados

**Cota inferior en la caja inicial** (forma sola, potencias escritas como productos):

| Función | Mínimo verdadero | GQF | `q2` | `q2kn` | `q2pc` | `q2full` |
|---|---|---|---|---|---|---|
| Ejemplo 4.1 | −12 | −24 | −18,25 | −18,25 | −18,25 | −18,25 |
| Prop. 4.4 | −24,06 | −92,17 | −58,05 | −58,05 | −39,24 | −39,22 |
| n = 6 | −418,5 | −813,5 | −492,7 | −492,7 | −482,4 | −481,2 |
| f₁ | −3,5 | −109 | −68,4 | −68,4 | −56,0 | −56,0 |
| f₃ | 0,45 | −89,5 | 0,45 | 0,45 | 0,45 | 0,45 |
| f₅ | −36 | −304 | −160 | −160 | −160 | −160 |
| f₆ | 5,77 | −201 | −70,25 | −70,25 | −7,875 | −7,875 |
| f₄ | 3 | −1,53·10⁸ | −7,92·10⁷ | −7,92·10⁷ | −7,86·10⁷ | −7,62·10⁷ |
| f₈ | −1,03 | −3,33·10¹⁷ | −2,50·10¹⁷ | −2,50·10¹⁷ | −1,67·10¹⁷ | −1,67·10¹⁷ |
| f₉ | −12 002 | −17 600 | −17 400 | −17 400 | −17 225 | −17 232 |
| f₁₀ | −0,62 | −1,40·10⁸ | −8,49·10⁷ | −8,32·10⁷ | −5,42·10⁷ | −5,42·10⁷ |
| f₂, f₇ | — | iguales a las nuestras | | | | |

En la cota superior los cierres estructurados pesan más: en la cuadrática de 6 variables (máximo verdadero
151,5), GQF 738,8, `q2` 349,7, `q2kn` 302,2, `q2pc` 227,2 y `q2full` 211,1.

**De dónde sale la diferencia, en la cuadrática de 6 variables** (cota inferior / superior):

| Paso | Intervalo |
|---|---|
| GQF como está publicada | [−813,5; 738,8] |
| + fusionar aᵢⱼ con aⱼᵢ | [−507,0; 432,2] |
| + lineal y cuadrado de cada símbolo juntos (= `q2`) | [−492,7; 349,7] |
| + cierre k-nomial (`q2kn`) | [−492,7; 302,2] |
| + bloques producto (`q2pc`, `q2full`) | [−482,4; 227,2] y [−481,2; 211,1] |

**En subcajas** (200 cajas aleatorias por escala; ancho nuestro / ancho GQF, media geométrica; intervalo de las
13 funciones):

| Ancho de la caja respecto de la inicial | `q2` | `q2pc` | `q2full` |
|---|---|---|---|
| 1 | 0,51 a 1,00 | 0,46 a 1,00 | 0,45 a 1,00 |
| 0,1 | 0,79 a 0,97 | 0,74 a 0,97 | 0,72 a 0,97 |
| 0,01 | 0,96 a 1,00 | 0,93 a 1,00 | 0,93 a 1,00 |

Con las potencias escritas como productos, nuestra cota inferior es al menos tan buena como la de GQF en todas
las cajas probadas.

## Lecturas

1. La representación es la misma, pero el cierre y el resto del producto no: en las funciones cuadráticas la GQF
   publicada pierde sobre todo por no fusionar los cruces simétricos.
2. La ventaja se concentra en cajas grandes. En cajas cien veces más chicas las dos formas difieren en menos de
   un 7 %: ahí manda la parte lineal, que es la misma.
3. Donde no ganamos: f₂ y f₇, monomios de grado 4 a 10 en [−10, 10]⁵, donde todo va al término de error en las
   dos. Y escribir xᵏ como potencia nos perjudica ahí: la tratamos como función, y en la caja inicial de f₇ el
   ancho es 2,1 veces el de GQF (en subcajas de escala 0,1 baja a 0,97).

## Notas

- f₂ tal como está impresa tiene mínimo −142 000 en [−10, 10]⁵, no −1 042 000 como dice la tabla 1 del artículo;
  el óptimo de f₇ tampoco calza con su fórmula impresa. Se usaron las fórmulas impresas. Los mínimos de f₁, f₃,
  f₅ y f₆ sí coinciden con los publicados.
- No se comparó la ramificación y acotación de ellos (Moore-Skelboe sin restricciones) con IBEX: son algoritmos
  distintos. La comparación es de la cota por caja.
- No se implementó su versión con coeficientes intervalo; `gqf.py` es la versión real.
