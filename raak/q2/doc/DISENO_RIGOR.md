# Rigor en punto flotante de las formas de grado 2: diseño

1 de diciembre de 2026 (cierre por bloques producto: 3 de diciembre). Describe cómo se reemplaza el margen heurístico de 10⁻¹³ (`QUAD2_MARGIN`) por cotas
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
- **Bloques producto (`q2pc`, `q2full`).** Ver la sección 8.1.
- **k-nomial con los cuadrados de la expresión (`q2sq`).** Ver la sección 8.2.
- **Con los cuadrados y los productos de la expresión (`q2pr`).** Ver la sección 8.3.

### 8.1 Bloques producto (3 de diciembre de 2026)

`prodk.h` busca, en dobles y sin redondeo dirigido, bloques (u_p, v_p) con soporte de a lo más 12 símbolos, y
acota

    zᵀHz = Σ_p (u_pᵀz)(v_pᵀz) + zᵀRz,   R = H − Σ_p ½(u_p v_pᵀ + v_p u_pᵀ).

Si R se **define** por esa resta como matriz de números reales, la identidad vale para bloques cualesquiera. La
búsqueda decide solo qué bloques se usan, así que queda como está. Lo que pasa a ser riguroso es lo que se
calcula a partir de los bloques que entrega:

1. **Bloques.** `prodk_interval` devuelve los bloques extraídos (soporte, u, v). Un bloque con algún
   coeficiente no finito se descarta.
2. **Residuo.** Cada entrada de R se encierra entre una cota superior y una inferior, acumuladas hacia arriba
   (la inferior, negada): para i ≤ j del soporte, ½(u_i v_j + v_i u_j) se acota por arriba con los productos
   redondeados hacia arriba, y por abajo con los productos de −u_i y −v_i. Es el esquema del cierre k-nomial.
   La diagonal aporta [mín(R_ii, 0), máx(R_ii, 0)] y cada par fuera de la diagonal ±2 máx(|R_ij|) con sus dos
   cotas.
3. **Rango de cada bloque.** El rango exacto de (uᵀz)(vᵀz) es el de x·y sobre el zonotopo plano de generadores
   (u_i, v_i), y se alcanza en su borde. Se usa `shifted_product_range` del parche 0016: recorre el borde con
   los vértices en intervalos y en cada arista incluye los dos extremos y el punto estacionario. El recorrido
   es el borde solo si los generadores están ordenados por ángulo sin error; el orden usa el predicado de
   `ibex_ExactMultFast.h` (filtro en dobles y, si el signo es dudoso, el producto cruz en precisión cuádruple,
   donde es exacto).
4. **Suma.** Los extremos superiores se suman hacia arriba y los inferiores negados. Se agrega η por entrada de
   H por las mitades de la matriz homogeneizada, como en el k-nomial. Desaparece el margen de 10⁻¹³.

El resultado se intersecta con el rango término a término, como hoy. El costo adicional es un recorrido con
intervalos por bloque extraído; la búsqueda evalúa muchos más candidatos de los que extrae.

**Verificación propia** (`tests/test_q2_cierre.cpp`): sobre las matrices H que aparecen al evaluar las
restricciones y sobre matrices aleatorias,

- referencia en precisión cuádruple de la misma expresión (rangos de los bloques con el recorrido exacto más
  el residuo): la cota rigurosa debe contenerla, y la diferencia mide cuánto se pierde;
- puntos z de [−1, 1]ᵐ evaluados en precisión cuádruple: zᵀHz debe estar en la cota (detecta errores de
  índices o de factores, independientes del redondeo);
- control: la cota en dobles de `prodk_interval`, sin margen, debe quedar por dentro de la referencia en una
  fracción apreciable de los casos.

### 8.2 Cuadrados de la expresión (9 de diciembre de 2026)

En una suma de cuadrados de expresiones compuestas (`ex8_4_4bis`) la búsqueda k-nomial no reconstruye, en la
matriz sumada, los cuadrados que la formaron (`results/32-ex8_4_4bis-intervalos`). El cierre `q2sq` los recuerda:

1. **Registro.** Con `Eval::track_sq`, cada producto X·X cuyo operando tiene dos o más símbolos en su parte
   lineal a guarda a en `Eval::sqpool[b]` y anota (b, 1) en la lista `sq` del resultado: Q contiene (aᵀz)².
2. **Propagación.** La lista sigue a la parte cuadrática: se suma en la suma, se escala con la forma (constantes,
   pendiente de una función linealizada) y, en un producto, se multiplica por el centro del otro factor. Las
   funciones por intervalos la vacían.
3. **Cierre.** Los pares (b, γ) de la forma final se pasan como bloques dados sign(γ)(√|γ| u_bᵀz)², se restan de H
   en dobles, la búsqueda k-nomial sigue sobre lo que queda, y la cota se calcula con todos los bloques por
   `knomial_blocks_bound`, que es el cálculo riguroso de `knomial_interval` separado en una función. Un bloque
   con un símbolo que ya no está en H o con coeficientes no finitos se descarta.
4. **Intersección.** El resultado se intersecta con el k-nomial sin bloques dados y con el término a término: la
   fila de `q2sq` nunca es peor que la de `q2kn`.

La lista es una pista, no un invariante. La cota recalcula el residuo H − Σ c_b u_b u_bᵀ con redondeo hacia
arriba para bloques cualesquiera, así que vale aunque la pista sea inexacta (redondeo de γ) o el cuadrado ya no
esté en Q (cancelado por otros términos). No se agregan supuestos ni cotas nuevas.

Con los otros cierres `track_sq` queda apagado y las listas vacías: su aritmética no cambia.

**Verificación.** `test_q2_contencion` con `fb = 4` sobre los problemas de optimización, los sistemas y
`q2_funciones.bch`; el barrido `results/33-q2sq` comprueba que `q2kn` da las mismas celdas que antes.

### 8.3 Productos de la expresión (10 de diciembre de 2026)

En la familia `chem` (productos de una variable por una forma con error, x·(ln(x/y) − c)) `sh` usa la mitad de
las celdas de `q2kn`, y `q2pc` lo iguala: lo que falta es el rango exacto de cada producto, que los bloques
k-nomiales no dan. `q2pc` los encuentra buscando en la matriz; el cierre `q2pr` los recuerda, como `q2sq` con los
cuadrados.

1. **Registro.** Con `Eval::track_pr`, cada producto X·Y de operandos distintos con tres o más símbolos entre sus
   dos partes lineales a_x, a_y guarda el par (a_x, a_y) en `Eval::prpool[p]` y anota (p, 1) en la lista `pr` del
   resultado: Q contiene (a_xᵀz)(a_yᵀz). Con un símbolo en cada factor el producto es un solo término z_i z_j, que
   el cierre término a término ya acota exacto. Los cuadrados (X·X) van a la lista `sq` de la sección 8.2.
2. **Propagación.** Igual que `sq`: suma, escala y producto por el centro del otro factor.
3. **Cierre.** Los pares (p, γ) se pasan como bloques (γ a_xᵀz)(a_yᵀz) junto con los cuadrados dados; se restan de H
   en dobles, la búsqueda k-nomial sigue sobre lo que queda, y la cota es `mixed_blocks_bound`: cada producto con
   el rango de x·y sobre su zonotopo plano (el recorrido con intervalos y el orden angular exacto de la sección
   8.1), cada cuadrado en c[0, s²] y el residuo entrada por entrada, encerrado entre cotas acumuladas hacia arriba.
4. **Límite.** Se usan a lo más `Q2_PR_MAX` productos (64 por omisión), los de mayor |γ|·‖a_x‖₁·‖a_y‖₁.
5. **Intersección.** Con el k-nomial sin bloques dados, con el de la sección 8.2 (solo los cuadrados dados) y con el
   término a término: la fila de `q2pr` nunca es peor que la de `q2kn` ni que la de `q2sq`. La intersección con
   `q2sq` se agregó el 15 de diciembre: con todos los productos como bloques dados no le queda nada a la búsqueda,
   y en `ex8_4_4bis` la fila salía peor que la de `q2sq`.

El rigor es el de las secciones 8.1 y 8.2: la cota recalcula el residuo H − Σ ½(u vᵀ + v uᵀ) − Σ c u uᵀ para bloques
cualesquiera, así que las listas son pistas y no invariantes. Lo que cierra `q2pr` con todos los bloques dados es
lo que haría una aritmética que cierra cada producto donde aparece; la intersección con `q2kn` agrega lo que se
gana al cerrar una sola vez.

**Verificación.** `test_q2_contencion` con `fb = 5`; resultados en `results/35-q2pr`.

### 8.4 Símbolo de error antes del cuadrado (15 de diciembre de 2026)

En el cuadrado de un operando con parte cuadrática, X = C_x + L_x + q̂_x con |q̂_x| ≤ r_x, la sección 4 guarda L_x² en
la matriz y manda T = 2L_x q̂_x + q̂_x² a un símbolo nuevo, con T ∈ [−2‖a_x‖r_x, 2‖a_x‖r_x + r_x²]. Se pierde que
(L_x + q̂_x)² ≥ 0: la cota inferior de las dos piezas baja hasta −2‖a_x‖r_x. En `ex8_4_4bis` eso deja la fila del
objetivo 27,9 por debajo de f en la caja inicial, contra 1,7 de `sh`.

Con los cierres que recuerdan cuadrados (`Eval::track_sq`) el cuadrado se arma así:

1. Como |q̂_x(z)| ≤ r_x para todo z de la caja, existe z_e ∈ [−1, 1] con q̂_x = r_x z_e. Se crea ese símbolo.
2. (L_x + q̂_x)² = (L_x + r_x z_e)² es un cuadrado exacto en los símbolos: entra completo en la matriz como a'a'ᵀ, con
   a' = (a_x, r_x), y se anota como un solo cuadrado dado. No queda resto T ni corrección de centro.
3. El término 2C_x q̂_x sigue exacto en la matriz, como antes: 2C_x Q_x y su constante.

La identidad X² = C_x² + 2C_x L_x + 2C_x q̂_x + (L_x + r_x z_e)² vale para el z_e de cada punto, así que la forma
encierra a X² con z_e libre en [−1, 1]. El redondeo se acota como en la sección 4 con ‖a'‖ = ‖a_x‖ + r_x en lugar
de ‖a_x‖ en W. El número de símbolos no cambia (z_e reemplaza al símbolo de T).

Cerrado término a término el resultado es el mismo intervalo que antes; la ganancia aparece cuando el cierre usa el
cuadrado dado, que vale [0, (‖a_x‖ + r_x)²]. Por eso solo se activa con `q2sq` y `q2pr`; `Q2_SQ_SYM=0` lo apaga.

**Verificación.** `test_q2_contencion` con `fb = 4` y `fb = 5`; resultados en `results/37-simbolo-cuadrado`.

### 8.5 Cierre conjunto de un cuadrado con su término lineal (17 de diciembre de 2026; retirado el 22)

**Retirado del código el 22 de diciembre de 2026.** Mejoraba los rangos de Colville y Dixon en la caja inicial y
no cambiaba las filas del LP, así que no servía al solver. Lo que sigue queda como registro de lo que se probó; el
último commit que lo trae es `f7a370f2` (variables `Q2_SQ_LIN=1` y `Q2_SQ_SYM=2|3`, funciones `sq_lin_J` y
`sq_dominant`), y con él se reproduce `results/44-cierre-conjunto`. `Q2_SQ_SYM` conserva solo el valor 0, que apaga
el símbolo antes del cuadrado de 8.4.

**El caso.** Para (x₁² − x₂)² en [−10, 10]², cuyo rango es [0, 12100], la multiplicación E da [−1900, 12100] y la
forma de grado 2 da [−3500, 12100] con todos los cierres. El operando es X = 50 − 10z₂ + q̂, con q̂ = 100z₁² − 50 y
|q̂| ≤ 50. La forma reducida escribe q̂ = 50ε y acota junto 2·50·50ε + (−10z₂ + 50ε)², que vale al menos −3400
(en ε = −1 el cuadrado no baja de 40²). La forma de grado 2 de 8.4 deja 2C_x q̂ exacto en la matriz (10000z₁²) y el
cuadrado con un símbolo z_e que ya no está ligado a z₁: acota las dos piezas por separado y obtiene 0 + 0.

**Cierre conjunto** (`Q2_SQ_LIN=1`; `sq_lin_J`, `sq_dominant`). En la matriz homogeneizada la última fila vale 1 y la
entrada (e, h) del residuo es la mitad del coeficiente lineal α de z_e. Si en un bloque (uᵀz)² el símbolo e domina,
U = |u_e| > S = Σ_{i≠e}|u_i|, entonces para todo z de la caja

    α z_e + (uᵀz)²  ≥  min_{t ∈ [0,1]}  −|α| t + max(0, U t − S)²  =: −J,     J ≤ |α|,

porque para z_e fijo el cuadrado no baja de max(0, U|z_e| − S)². El mínimo es −|α| + (U − S)² si |α| ≥ 2U(U − S), y
−|α|S/U − α²/(4U²) si no. Por separado se obtiene −|α| + 0, así que la cota inferior sube en |α| − J (la superior,
para un bloque con signo negativo). Rigor: el mínimo decrece con |α| y con S, de modo que basta evaluarlo en cotas
superiores de ambos; las dos fórmulas se calculan hacia +∞ y la segunda rama solo se usa si la comparación
|α| ≥ 2U(U − S) se cumple con el lado derecho redondeado hacia arriba. La primera fórmula es una cota válida en
cualquier caso (es el mínimo sin la restricción t ≤ 1). El término lineal de cada símbolo se une a lo más a un
bloque por lado, el de mayor ganancia. Vale para bloques cualesquiera, dados o encontrados por la búsqueda.

**Reducción del operando** (`Q2_SQ_SYM=2`). El cierre conjunto solo actúa si el término lineal está en el símbolo
del cuadrado, y con 8.4 no lo está. Cuando la parte cuadrática del operando domina a la lineal, r_x > ‖a_x‖₁, el
operando entero se reduce a la forma afín C_x + L_x + r_x z_e antes de elevar al cuadrado, como en una forma
reducida: X² = C_x² + 2C_x(L_x + r_x z_e) + (L_x + r_x z_e)². Se pierde 2C_x Q_x exacto en la matriz (y los cuadrados
y productos anotados del operando), y se gana que 2C_x r_x z_e queda ligado al cuadrado. La condición de dominancia
es la misma que hace positivo |α| − J. `Q2_SQ_SYM=3` reduce siempre (solo para medir: empeora Rosenbrock).

**Medición** (`results/44-cierre-conjunto`). En las nueve funciones de Skalna y Hladík, con las dos opciones,
Colville pasa de 22,4 a 13,6 % de sobrestimación y Dixon de 22,4 a 13,5 (E: 13,6 y 13,6); Leon de 24,4 a 22,4,
Rosenbrock de 32,3 a 28,1, Booth de 19,9 a 14,7 (`q2sq`). En las filas del LP de 435 instancias casi no cambia nada:
69 filas de 33 581 más angostas, en 11 instancias (`dixchlng` 0,979, `rosenbrock10` 0,982), y 4 más gruesas en la
última cifra. La dominancia solo se da en cajas grandes; en las del árbol la parte cuadrática es chica frente a la
lineal. En los rangos, buena parte de la ganancia viene de unir el cuadrado con el término lineal de una variable,
que en la fila del LP queda fuera del resto.

**Verificación.** `results/44-cierre-conjunto/test_sqlin.cpp`: `sq_lin_J` contra el mínimo en precisión cuádruple
(200 000 casos, sin fallas, holgura relativa menor que 10⁻¹⁵) y las cotas con bloques contra muestreo de la forma
(20 000 matrices, sin fallas, nunca peor que sin el cierre conjunto). `test_q2_contencion` con las tres
combinaciones de las variables.

**Lo mismo para los productos.** Es el cierre conjunto de 8.7, que sí quedó en el código.

### 8.6 Pendiente de la linealización de funciones (17 de diciembre de 2026, experimental)

Apagado por omisión (`Q2_SLOPE`); sin la variable el comportamiento no cambia. Queda por decidir si se activa.

La sección 5 usa la pendiente de la secante, que da la banda más angosta. La banda es rigurosa con cualquier
pendiente α: sus extremos se buscan en los extremos del dominio y en las soluciones de f′(t) = α, encerradas con
intervalos, sea cual sea α. Lo que cambia con α es la fila, no su validez.

La banda más angosta no da la mejor cota. Para una función convexa creciente sumada al objetivo, el hiperplano
inferior es una tangente; con la secante es la tangente en el punto donde f′ iguala a la secante, y su mínimo en la
caja queda por debajo del de la tangente en el punto medio. Para x³ en [1, 3]: secante 13, banda de 6,04 y cota
inferior −5,04; derivada en el punto medio 12, banda de 7 y cota −4. La fila de E para x³ (producto x·x·x)
coincide con la del promedio de las dos pendientes: 12,5, banda de 6,51 y cota −4,51.

| `Q2_SLOPE` | Pendiente |
|---|---|
| 0 | Secante (por omisión) |
| 1 | Derivada en el punto medio del dominio, en dobles |
| 2 | Promedio de las dos |
| 4, 5 | 1 y 2 en las funciones cuyo resultado no entra después en un producto de dos formas, una potencia u otra función (`Tape::under_nl`); la secante en las demás |

Los modos 6 y 7 son 4 y 5 con una condición más: que la función sea convexa o cóncava en todo el dominio
(`conv_dom`, decidido con intervalos: exp, log y sqrt siempre; 1/x y las potencias impares si el dominio no cruza
el cero; sin y cos si la función no cambia de signo en el dominio). La tangente en el punto medio es un buen
hiperplano para una función convexa o cóncava y no para una que oscila. Esa condición solo elige la pendiente.

`Tape::under_nl` se calcula una vez al armar la cinta, con un recorrido hacia atrás: suma, resta, cambio de signo y
producto por una constante heredan la marca de su nodo; cualquier otra operación marca a sus hijos. Una derivada
no finita deja la secante; `abs` no cambia.

**Medición** (`results/46-pendiente-funciones`, solo celdas). En `harker`, `q2kn` pasa de 79 274 celdas a 26 460
con el modo 4 (E: 52 784), estable con cinco holguras; en `ex8_2_4` de 5 104 a 3 006 (E: 3 454); en `ex7_2_3` de
27 544 a 17 530 (E: 17 532), con más ruido. Cambiar la pendiente en todas las funciones (modos 1 y 2) empeora
`synt` (1,44 y 1,22 veces las celdas): cuando la función entra en un producto, la banda angosta vale más. Con la
regla estructural `synt` y `synl` no cambian y el conjunto del artículo mejora 1 % en celdas en promedio. El modo 6
da lo mismo en promedio y quita la pérdida de `hs099` (cosenos sobre dominios anchos). Con tiempos, en 215
instancias del artículo: el modo 6 da 0,989 de las celdas y 0,978 del tiempo de la secante con `q2kn`, y 0,993 y
0,980 con `q2pr`; `harker` baja de 186,7 s a 59,2 s.

**Verificación.** `test_q2_contencion` con las pendientes 1 y 2 (los modos 4 y 5 usan en cada función una de las
pendientes 0, 1 o 2).

### 8.7 Productos y funciones de dominio ancho (17 de diciembre de 2026)

Estado desde el 22 de diciembre de 2026: el cierre conjunto de productos está **activo por omisión** en `q2pr`
(`Q2_PR_LIN=0` lo apaga, para comparar); la función de dominio ancho sigue como opción experimental, apagada
(`Q2_FLAT=1`); la reducción del operando antes del producto se **retiró del código** (último commit que la trae:
`f7a370f2`). Resultados en `results/49-productos-funciones` y `results/50-largas-pendiente-flat`.

**Cierre conjunto de un producto anotado** (solo `q2pr`; activo por omisión). En el producto de dos formas con error,
X = C_x + L_x + δ_x z_e e Y = C_y + L_y + δ_y z_f, la sección 4 deja en la parte lineal C_y δ_x z_e + C_x δ_y z_f y
en la matriz el producto (L_x + δ_x z_e)(L_y + δ_y z_f), que `q2pr` anota como un bloque. El cierre de 8.3 acota
el bloque con su rango exacto y los dos términos lineales aparte. La multiplicación E acota todo junto, y de ahí
viene su ventaja sobre SH cuando los dos operandos tienen error y centro no nulo. Aquí se hace lo mismo en el
cierre: para cada producto anotado se busca un símbolo propio de cada factor (está en u y no en v, o al revés) con
término lineal α, β en el residuo, y se acota

    g(z) = (ūᵀz + u_e z_e)(v̄ᵀz + v_f z_f) + α z_e + β z_f.

g es afín en z_e y en z_f, así que sus extremos están con (z_e, z_f) en las cuatro esquinas de [−1, 1]²; en cada
una vale un producto desplazado (ūᵀz + s₁u_e)(v̄ᵀz + s₂v_f) más s₁α + s₂β, cuyo rango da el recorrido del zonotopo
con desplazamiento (`shifted_product_range`, el mismo de E). Por la simetría z → −z, las esquinas (s₁, s₂) y
(−s₁, −s₂) tienen el mismo rango del producto: bastan dos recorridos. Rigor: α y β se toman como el intervalo que
encierra la entrada del residuo (como en 8.5), el recorrido es con intervalos, y las dos entradas se quitan del
residuo porque ya están acotadas. Si solo un factor tiene símbolo propio no hay ganancia (E coincide con SH) y se
usa el cierre de 8.3. Los demás símbolos propios quedan como generadores y sus términos lineales en el residuo.

**Reducción de un operando antes del producto** (`Q2_PR_SYM`, solo `q2pr`; retirada, resultado negativo). Si un operando tiene parte cuadrática,
el resto T = L_x q̂_y + L_y q̂_x + q̂_x q̂_y va a un símbolo nuevo y el producto anotado solo cubre L_x L_y. Con
`Q2_PR_SYM=3` el operando se reduce antes a C + L + r z_e (como en 8.4 y 8.5): el producto entero queda en la matriz
y anotado, y el término C_y r_x z_e queda en el símbolo, donde el cierre conjunto lo usa. Se pierde C_y Q_x exacto.
`Q2_PR_SYM=2` lo hace solo si r domina a la parte lineal del operando.

**Función de dominio ancho** (`Q2_FLAT=1`, todos los cierres; apagada por omisión). La linealización αX + banda multiplica por |α| el
resto del operando y le suma la banda. Si el dominio es ancho (un seno sobre varios períodos, una raíz sobre un
intervalo que toca el cero) eso puede superar el ancho del intervalo f(dominio). Cuando
diam f(dominio) < |α|·(ancho del resto de X) + (ancho de la banda), se guarda el intervalo: centro a la constante y
radio a un símbolo nuevo, como en las funciones evaluadas por intervalos de la sección 5. Es la pendiente 0, que
es válida como cualquier otra.

Este es el caso de `schwefel5`: en x·sin(√√(x²)) sobre [−500, 500] la fila de E mide 1 000 y la de `q2` 1 398. La
pérdida no está en el producto, como se pensó primero, sino en el seno: su operando tiene un resto de ancho 33,5,
la secante lo multiplica por 0,017 y el resultado se suma a una banda que ya mide 2. Con `Q2_FLAT=1` la fila mide
1 000.

El criterio es local: guardar el intervalo corta la dependencia con el operando, que más arriba podía cancelarse.
En las 33 581 filas medidas, 2 946 quedan más angostas y 15 más gruesas (la peor, 6,8 %).

**Verificación.** `results/49-productos-funciones/test_prlin.cpp` (cota conjunta contra muestreo y contra la cota
sin el cierre conjunto: 20 000 matrices, ninguna falla y ninguna cota peor) y `test_q2_contencion` con las opciones
(696 corridas por combinación, sin fallas).

**Resultado.** `Q2_PR_LIN` reproduce la fila de E en el producto de dos funciones y nunca engruesa una fila; en el
solver da 5 % menos de celdas en `synt` y corrige `ex7_2_3` (27 544 → 18 962 celdas; E 17 532). Con `Q2_FLAT`
ninguna de las 435 instancias queda con la fila más gruesa que la de E, pero las celdas del solver no cambian de
forma medible. `Q2_PR_SYM` engruesa más filas de las que mejora y empeora el solver (1,14 en celdas): resultado
negativo. En las instancias largas (`results/50-largas-pendiente-flat`) `Q2_PR_LIN` mejora la cota de `hs111` y da
3,9 % menos de celdas en `hs102`, y `Q2_FLAT` no aporta. De ahí el estado de arriba.

## 9. Fuera de alcance

- La aproximación cuadrática de funciones (`Q2_UNARY=quad|quadmuestreo`), apagada por omisión y documentada
  como resultado negativo. Sigue sin ser rigurosa.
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

Implementadas las secciones 3 a 8 el 1 de diciembre, salvo los cierres por bloques producto, que se agregaron
el 3 de diciembre (sección 8.1; resultados más abajo).

| Archivo | Cambio |
|---|---|
| `src/ibex_Quad2.h` | campo g y normas en la forma; rangos hacia fuera; producto, funciones y evaluación según las secciones 4 a 6; cierre final sin margen para `q2` y `q2kn` |
| `src/ibex_LinearizerQuad2.h` | fila según la sección 7 |
| `tests/test_q2_contencion.cpp`, `tests/q2_funciones.bch` | prueba nueva y un sistema artificial que ejercita todas las funciones |
| `tests/test_q2_validez.cpp`, `tests/test_q2_ancho.cpp` | adaptadas; la de validez ya no usa margen |
| `scripts/prueba_contencion.sh` | repite las pruebas de contención |
| `src/prodk.h` (3 de diciembre) | la búsqueda entrega los bloques extraídos |
| `src/ibex_Quad2.h` (3 de diciembre) | `product_blocks_bound`: residuo y rangos de los bloques hacia fuera; cierre sin margen para `q2pc` y `q2full` |
| `tests/test_q2_cierre.cpp` (3 de diciembre) | cota de los bloques frente a su referencia en precisión cuádruple |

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

### Cierre por bloques producto (3 de diciembre)

Sección 8.1 implementada; resultados en `raak/results/27-rigor-q2pc/`:

- `test_q2_cierre` sobre 40 000 matrices aleatorias y 259 000 matrices de 299 sistemas, con pares y con
  triples: la cota rigurosa contiene siempre a la referencia en precisión cuádruple y la excede en a lo más
  8·10⁻¹⁴ de su ancho; ningún punto evaluado queda fuera. Control: la cota en dobles sin margen queda por
  dentro de la referencia en el 46 % de las matrices aleatorias;
- contención nodo por nodo con la fila cerrada por bloques: 128 millones de comprobaciones y 2,6 millones de
  filas, ninguna falla;
- frente al binario sin modificar (221 problemas a 30 s, 17 sistemas a 120 s): ninguna inconsistencia de
  óptimos, mismo estado y soluciones en los sistemas, celdas 1,008 (`q2pc`) y 1,004 (`q2full`), tiempo por
  celda 1,05 y 1,02;
- entre cierres, a 30 s: `q2kn` resuelve 187 de 221, `q2pc` 182 y `q2full` 171; `q2pc` cuesta 1,6 veces `q2kn`
  por celda.

### Pendiente y notas

- Barrido con límites largos (1800 s) con los cuatro cierres.
- Abaratar `q2pc`: la búsqueda de bloques, no el cierre riguroso, es lo que cuesta.
- Revisar el costo en las funciones (reutilizar el intervalo del nodo para los extremos de la banda).
- La cota del producto supone que cada clave de la parte cuadrática recibe a lo más cuatro productos; vale
  porque los índices de una parte lineal no se repiten.
- `Q2_UNARY` (aproximación cuadrática de funciones, apagada por omisión) sigue sin ser rigurosa.
