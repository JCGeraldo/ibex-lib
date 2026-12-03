# Rigor en punto flotante de las formas de grado 2: diseño

1 de diciembre de 2026. Describe cómo se reemplaza el margen heurístico de 10⁻¹³ (`QUAD2_MARGIN`) por cotas
demostrables del redondeo en `src/ibex_Quad2.h` y `src/ibex_LinearizerQuad2.h`. El estado de la implementación
y las pruebas están al final.

## 1. Qué se garantiza

Cada nodo de la cinta guarda una forma

    F = (c, a, Q, g):   c + aᵀz + zᵀQz,   con una cota de redondeo g ≥ 0.

Los primeros n símbolos son las variables: zᵢ = (xᵢ − mᵢ)/rᵢ, con mᵢ y rᵢ dobles tales que la caja de xᵢ está
contenida en [mᵢ − rᵢ, mᵢ + rᵢ] como números reales. Los demás son símbolos de error.

**Invariante.** Para todo x de la caja donde el nodo está definido, existen valores de los símbolos de error
en [−1, 1] tales que

    | f(x) − (c + aᵀz + zᵀQz) | ≤ g.

Además cada nodo guarda un intervalo d que contiene f(x) para todo x de la caja (como hoy).

`g` es un solo número por forma. No se crea un símbolo por cada redondeo, porque cada símbolo nuevo agranda
los productos posteriores.

## 2. Supuestos

- Dobles IEEE 754, sin precisión extendida ni contracción en multiplicación-suma (se compila con `-msse3
  -frounding-math`, como el resto de IBEX).
- La aritmética de intervalos de IBEX (gaol) es rigurosa, incluidas `exp`, `log`, `sqrt`, `sin`, `cos`, `pow`,
  `acos`, `asin` y `root`.
- Dentro de las funciones de `quad2` el modo de redondeo es hacia +∞. Es el modo en que ya corre IBEX con gaol
  (comprobado con un programa de prueba), pero `Eval::eval`, `remainder_bound` y el linearizador lo fijan
  explícitamente y lo restauran al salir.

## 3. Cota de un redondeo

Sea ε = 2⁻⁵² y η = 2⁻¹⁰⁷⁴ (el menor doble positivo). Para una operación +, −, ×, / con resultado exacto p y
resultado en dobles fl(p) finito, **en cualquier modo de redondeo**:

    | fl(p) − p | ≤ ε |p| + η     y     | fl(p) − p | ≤ ε |fl(p)| + η.

En la suma y la resta de dobles el término η sobra (un resultado subnormal es exacto).

Consecuencia: las cotas del error de los coeficientes no dependen del modo de redondeo. El redondeo hacia
arriba solo se necesita para que las sumas de valores absolutos (normas, radios, el propio g) queden por
encima de su valor exacto. Las cotas inferiores se acumulan negadas.

Notación: ‖a‖ y ‖Q‖ son las sumas de valores absolutos de los coeficientes; N(F) = ‖a‖ + ‖Q‖. Se calculan una
vez por nodo, hacia arriba. Es el mismo recorrido que hoy calcula la «magnitud acumulada».

## 4. Operación por operación

En cada caso: la forma exacta que resulta de operar las formas guardadas, lo que se guarda, y cómo crece g.
`mag(d)` es el mayor valor absoluto del intervalo del nodo.

| Operación | Coeficientes guardados | g del resultado |
|---|---|---|
| Variable | c = mᵢ, aᵢ = rᵢ (rᵢ = máx(mᵢ − lb, ub − mᵢ), hacia arriba) | 0 |
| Constante | exacta | 0 |
| Constante intervalo | centro y radio (hacia arriba), símbolo nuevo | 0 |
| X ± Y | sumas en dobles | g_x + g_y + ε (\|c\| + N(R)) |
| −X | exactos | g_x |
| α X + banda (función) | productos en dobles; constante con intervalos | \|α\| g_x + g_c + ε N(R) + η k |
| X · Y | ver abajo | g_x mag(d_y) + g_y (mag(d_x) + g_x) + g_c + 8ε W + 8η k |

k es el número de coeficientes del resultado y g_c el radio del intervalo con que se calcula la constante.

**Suma.** Los coeficientes que están en un solo operando se copian. Los que están en ambos tienen error a lo
más ε por el valor guardado, así que el total es a lo más ε por la norma del resultado.

**Producto.** Sea q_x(z) = zᵀQ_x z y [q_x⁻, q_x⁺] su rango término a término (extremo inferior hacia abajo,
superior hacia arriba). Se elige un doble C_x cercano a c_x + centro de ese rango, y se define el centro
*efectivo* m_x = C_x − c_x como número real. Entonces, exactamente,

    X = C_x + L_x(z) + q̂_x(z),   q̂_x = q_x − m_x,   |q̂_x| ≤ r_x,

con r_x = máx(q_x⁺ − m_x, m_x − q_x⁻) calculado hacia arriba. Lo mismo para Y. Desarrollando,

    X·Y = [C_xC_y − C_y m_x − C_x m_y] + (C_y a_x + C_x a_y)ᵀz + zᵀ(C_y Q_x + C_x Q_y + a_x a_yᵀ)z + T,
    T = L_x q̂_y + L_y q̂_x + q̂_x q̂_y,   |T| ≤ ‖a_x‖ r_y + ‖a_y‖ r_x + r_x r_y.

- El resto T va a un símbolo de error nuevo, con el radio calculado hacia arriba. En un cuadrado,
  T ∈ [−2‖a_x‖r_x, 2‖a_x‖r_x + r_x²], como hoy.
- La constante se calcula con intervalos; se guarda su punto medio y su radio g_c se suma a g.
- Cada coeficiente lineal son dos productos y una suma: error a lo más 3ε(|C_y a_i| + |C_x b_i|) + 3η.
- Cada coeficiente cuadrático son hasta cuatro productos y tres sumas: error a lo más 5ε por la suma de los
  valores absolutos de sus cuatro términos, más 7η.
- Sumando sobre todos los coeficientes, el error es a lo más 5ε W + 7η k, con

      W = |C_y| (‖a_x‖ + ‖Q_x‖) + |C_x| (‖a_y‖ + ‖Q_y‖) + ‖a_x‖ ‖a_y‖.

  En el código se usa 8ε = 2⁻⁴⁹ y 8η, para dejar holgura sobre esta cuenta.
- Propagación: si f_x = X + e_x y f_y = Y + e_y con |e| ≤ g, entonces f_x f_y − XY = e_x f_y + e_y X, y
  |f_y| ≤ mag(d_y), |X| ≤ mag(d_x) + g_x.

Si las partes cuadráticas están vacías, m_x = 0, C_x = c_x y r_x = 0 exactamente: no aparece ningún símbolo
nuevo, igual que hoy.

## 5. Funciones (exp, log, sqrt, 1/x, sin, cos, abs, xᵏ)

La linealización f(t) ∈ αt + [d₁, d₂] para t en el dominio [l, h] es válida con **cualquier** pendiente α. Se
conserva la pendiente de la secante calculada con la biblioteca matemática; lo que pasa a ser riguroso es la
banda:

- g(t) = f(t) − αt alcanza sus extremos en l, en h o en un punto interior donde f′(t) = α (o en 0 para abs).
- g se evalúa con intervalos en l y en h.
- Las soluciones de f′(t) = α se encierran invirtiendo f′ con intervalos:

  | f | soluciones de f′(t) = α |
  |---|---|
  | exp | log α |
  | log | 1/α |
  | sqrt | 1/(4α²) |
  | 1/x | ±sqrt(−1/α), con el signo del dominio |
  | xᵏ | raíz (k−1)-ésima de α/k, y su opuesta si k es impar |
  | sin | ±acos α + 2πn |
  | cos | asin(−α) + 2πn y π − asin(−α) + 2πn |

  Cada encierro se intersecta con [l, h] y g se evalúa sobre él con intervalos. Como el encierro mide unos
  pocos ulp, la sobreestimación es despreciable.
- d₁ es el menor extremo inferior y d₂ el mayor extremo superior de esas evaluaciones.
- Un candidato de más dentro del dominio no daña: g evaluada en un punto del dominio está dentro de su rango.
- En sin y cos con más de 400 períodos en el dominio se usa la banda [−1, 1] − α[l, h], con intervalos.
- En sqrt con l < 0 el dominio se recorta en 0 (hoy se recorta en 10⁻³⁰⁰, que deja fuera el tramo [0, 10⁻³⁰⁰)).

El centro de la banda va a la constante, su radio (hacia arriba) a un símbolo nuevo, y el error de entrada se
propaga como |α| g_x.

Si el radio de la banda es del tamaño del redondeo de su propia evaluación (a lo más 32ε por la magnitud de
f y de αt, lo que ocurre con dominios muy estrechos), no se crea el símbolo y el radio se suma a g. La cota es
la misma y se evita agrandar los productos posteriores. Se agregó durante la implementación: sin esto, en
cajas de ancho relativo 10⁻⁸ las formas tenían un tercio más de símbolos que antes.

**Dominio casi puntual** (h − l ≤ 10⁻¹⁵ máx(1, |l|)). Hoy se guarda f evaluada en el punto medio, sin error.
Pasa a guardarse el punto medio del intervalo f([l, h]) y su radio se suma a g.

**Funciones evaluadas por intervalos** (tan, atan, cosh, …). Como hoy: punto medio y radio a un símbolo nuevo;
el radio se calcula hacia arriba.

## 6. Rango de la forma e intervalo por nodo

El rango de c + aᵀz + zᵀQz (cada símbolo con su término lineal y su diagonal, el resto término a término) se
calcula hacia fuera:

- el máximo de a z + q z² en [−1, 1] es a²/(4|q|) si q < 0 y |a| < 2|q|, y q + |a| en otro caso; el mínimo es
  simétrico. La comparación |a| < 2|q| es exacta en dobles (hoy se compara |a/(2q)| < 1, que puede fallar por
  redondeo de la división);
- la cota superior se acumula hacia arriba, y la inferior negada.

El intervalo del nodo es la operación por intervalos intersectada con [rango inferior − g, rango superior + g].
Desaparece el margen.

## 7. Fila del LP

Con ρᵢ = fl(aᵢ/rᵢ) y los mismos mᵢ, rᵢ de la evaluación:

    aᵢ zᵢ = ρᵢ (xᵢ − mᵢ) + (aᵢ − ρᵢ rᵢ) zᵢ,   |(aᵢ − ρᵢ rᵢ) zᵢ| ≤ |aᵢ − ρᵢ rᵢ|.

- El término |aᵢ − ρᵢ rᵢ| se acota con intervalos y se suma en `err`. Reemplaza a `|fila|·2⁻⁵⁰`, que venía del
  linearizador de ibex-affine y no escala con el radio.
- El centro Σ ρᵢ mᵢ se calcula con intervalos (hoy el producto ρᵢ mᵢ se hace en dobles antes de entrar al
  intervalo).
- Con el resto en [L, U], la fila queda ρᵀx ≤ −(c − centro) − L + (g + err), redondeada hacia arriba, y la
  simétrica para ≥. Desaparece el margen.

La resolución del LP en punto flotante no es parte de este diseño: de eso se ocupa `CtcPolytopeHull`, igual
que con los demás linearizadores.

## 8. Cierre final

- **Término a término (`q2`).** Es el rango de la sección 6 aplicado al resto. Riguroso.
- **k-nomial (`q2kn`).** `knomial_interval` ya recalcula el residuo a partir de la matriz y de los bloques con
  redondeo hacia arriba (esquema del parche 0013), y la cota vale para bloques cualesquiera. La matriz
  homogeneizada se arma con mitades exactas; se agrega η por entrada para cubrir el caso subnormal.
- **Bloques producto (`q2pc`, `q2full`).** `prodk.h` trabaja en dobles sin redondeo dirigido. **Queda para una
  segunda etapa.** Mientras tanto conserva un margen heurístico sobre su cota y no es riguroso.

## 9. Fuera de alcance

- La aproximación cuadrática de funciones (`Q2_UNARY=quad|quadmuestreo`), apagada por omisión y documentada
  como resultado negativo. Sigue sin ser rigurosa.
- Los cierres `q2pc` y `q2full` (sección 8).
- Desbordamientos: si algún coeficiente, norma o g deja de ser finito, la restricción no aporta fila en esa
  caja, como hoy.

## 10. Verificación

1. **`tests/test_q2_validez.cpp`** (el del repositorio de origen), sin margen: en cajas aleatorias alrededor de
   soluciones conocidas, el intervalo del nodo raíz y la relajación deben contener el valor de cada
   restricción.
2. **`tests/test_q2_contencion.cpp`** (nuevo), nodo por nodo:
   - con intervalos: en puntos de la caja, el valor del nodo debe intersectar el rango de la forma con los
     símbolos de error libres, ensanchado en g, y debe estar en el intervalo del nodo. Una falla es un error
     seguro;
   - con precisión cuádruple, en los nodos sin símbolos de error (polinomios de grado hasta 2 en las
     variables): la diferencia entre el valor del nodo y el de la forma debe ser a lo más g. Mide cuán ajustada
     es la cota y sirve de control: con g = 0 la prueba debe fallar.
3. **De punta a punta:** mismas soluciones y óptimos que el binario sin modificar, y número de celdas parecido.
4. **Costo:** tiempo por instancia frente al binario sin modificar, compilado aparte en la misma sesión. No se
   agregó un interruptor dentro del binario, para no mantener dos versiones del mismo código.

## 11. Estado (1 de diciembre de 2026)

Implementadas las secciones 3 a 8, salvo los cierres por bloques producto. Sin confirmar en git.

| Archivo | Cambio |
|---|---|
| `src/ibex_Quad2.h` | campo g y normas en la forma; rangos hacia fuera; producto, funciones y evaluación según las secciones 4 a 6; cierre final sin margen para `q2` y `q2kn` |
| `src/ibex_LinearizerQuad2.h` | fila según la sección 7 |
| `tests/test_q2_contencion.cpp`, `tests/q2_funciones.bch` | prueba nueva y un sistema artificial que ejercita todas las funciones |
| `tests/test_q2_validez.cpp`, `tests/test_q2_ancho.cpp` | adaptadas; la de validez ya no usa margen |
| `scripts/prueba_contencion.sh` | repite las pruebas de contención |

### Pruebas ligeras

Todas en la misma sesión. «Sin modificar» es el binario compilado del commit de origen (`~/ibex-q2-verif`).

**Contención** (`scripts/prueba_contencion.sh`: 306 sistemas, 30 cajas y 10 puntos por caja, con los cierres
término a término y k-nomial):

- 594 corridas sin fallas de 612. Las otras 18 son nueve sistemas de 500 a 1000 variables que no terminan en
  120 s.
- 148,5 millones de comprobaciones con intervalos nodo por nodo y 5,2 millones de filas: ninguna falla.
- 107,6 millones de comprobaciones en precisión cuádruple, 34,6 millones con redondeo real distinto de cero:
  ninguna supera g. El mayor cociente redondeo/g observado es 0,9999: la cota de la suma se alcanza.
- `q2_funciones.bch` (2 000 cajas): sin fallas con los dos cierres.
- Controles: con g = 0 fallan todas las comprobaciones en precisión cuádruple con redondeo no nulo; con los
  símbolos de error reducidos a [−0,9; 0,9] falla el 11 % de las comprobaciones con intervalos.

**Validez** (`test_q2_validez`, sin margen, 200 cajas por solución): Pramanik, ponts-geo, Directkin y Neveu1,
1,64 millones de comprobaciones por cierre, ninguna falla.

**De punta a punta** (8 problemas de optimización a 30 s y 4 sistemas a 120 s; `q2`, `q2kn`, `q2pc`):

- las 36 corridas terminan en el mismo estado que con el binario sin modificar; los 4 sistemas dan las mismas
  soluciones (2, 128, 2, 128) y los óptimos coinciden dentro de la precisión pedida;
- 19 corridas con el mismo número de celdas; otras 14 difieren, 12 de ellas en 3 % o menos y dos en más (62
  celdas frente a 52 y 730 frente a 836);
- `ex14_2_7` cambia entre −15 % y +55 %. Es ruido: su óptimo es 0 y el cierre depende de cuándo aparece un
  punto factible. Con ocho semillas las dos versiones se mueven entre 2 784 y 5 734 celdas (media geométrica
  del cociente: 1,07 con `q2`, 0,94 con `q2kn`).

**Holgura de la fila** (`ex14_2_7`, 1 100 evaluaciones por escala, cierre término a término): ancho del resto
más dos veces el término de redondeo, versión rigurosa sobre versión sin modificar. Mediana 1,00 en cajas de
ancho relativo 10⁻²; 0,51 en 10⁻⁵; 0,011 en 10⁻⁶; 0,0003 en 10⁻⁷. El margen de 10⁻¹³ dominaba en las cajas
chicas; g es unas mil veces menor.

**Costo** (tiempo por celda, mínimo de 3 repeticiones alternadas, un proceso a la vez; 9 instancias con `q2`
y `q2kn`): media geométrica 1,04 frente al binario sin modificar, entre 0,95 y 1,16. El máximo es `ex6_2_8`,
con muchos logaritmos (tres evaluaciones de intervalos por función en vez de tres llamadas a la biblioteca
matemática).

### Barrido del 2 de diciembre

221 problemas de optimización (30 s, 300 s y cinco semillas) y 17 sistemas (120 s y 900 s), en
`raak/results/26-rigor-q2/`:

- ninguna inconsistencia de óptimos, mismo estado y mismas soluciones en los 17 sistemas;
- celdas rigurosa / sin modificar: 0,97 a 1,02 según la corrida, 1,00 quitando las instancias bimodales;
- las diferencias grandes en instancias sueltas son ruido: la holgura de la fila nunca es mayor en la versión
  rigurosa, y una holgura artificial de 10⁻¹³ a 10⁻⁹ mueve las celdas sin tendencia;
- tiempo por celda 1,06 (1,02 en formas cuadráticas, 1,04 en Ibex, 1,06 a 1,11 en las sintéticas).

### Pendiente y notas

- Cierres `q2pc` y `q2full` (sección 8).
- Barrido con límites largos (1800 s) y con `q2pc`, cuando su cierre sea riguroso.
- Revisar el costo en las funciones (reutilizar el intervalo del nodo para los extremos de la banda).
- La cota del producto supone que cada clave de la parte cuadrática recibe a lo más cuatro productos; vale
  porque los índices de una parte lineal no se repiten.
