# Por qué `sh` le gana a `q2kn` en `ex8_4_4bis`: la fila del objetivo (9 de diciembre de 2026)

`ex8_4_4bis` minimiza una suma de 12 cuadrados de expresiones compuestas,
`(x14/exp(x15*ln(c)) + x13 - 5)^2 + ...`, sobre 5 variables. `sh` la resuelve con 10 294 celdas y `q2kn` con
17 368 (`29-sh-largo`); subir k no cambia eso (`31-ex8_4_4bis-kn-k`). Aquí se compara la fila que cada aritmética
saca del objetivo, completo y cuadrado por cuadrado, en la caja inicial y en cajas reducidas alrededor del óptimo.

| Archivo | Qué es |
|---|---|
| `diag.cpp` | Evalúa el objetivo y cada cuadrado con `af2`, `sh`, `exact` (ibex-affine) y `q2`, `q2kn`, `q2pc`, `q2full`; escribe `filas.tsv` |
| `analisis.py`, `analisis.txt` | Tablas a partir de `filas.tsv` |
| `k6/` | Lo mismo con `Q2_KN_K=6` |
| `con-q2sq/` | Lo mismo después de implementar el cierre `q2sq` (`33-q2sq`): `diag.cpp` agrega su fila; las demás no cambian |

Desde el 15 de diciembre `diag.cpp` escribe también la fila de `q2pr` y evalúa con las listas de cuadrados y productos
activas; con `Q2_SQ_SYM=0` reproduce las filas de los cierres de `q2` de esta carpeta (`37-simbolo-cuadrado/filas-sin`). Las de `sh`
y `exact` cambian en el último dígito por el parche 0019 (`34-lineas-base`).

Toda fila es f(x) ∈ c + aᵀt + [L, U], con t las variables normalizadas a [−1, 1]. La parte lineal resulta la misma
en todas las aritméticas (Σ|aᵢ| = 7,673 en la caja inicial); lo que cambia es [L, U]. Se mide el **hueco inferior**
f(centro) − (c + L): cuánto queda la fila por debajo de f en el centro de la caja. Es lo que importa para la cota
inferior de un problema de minimización. Las cajas reducidas son la caja inicial encogida alrededor del óptimo
(escala 0,1 = un décimo del radio en cada variable). El rango de f es por muestreo (20 000 puntos y los vértices).

Para repetir (compilación de `raak/q2/scripts/build.sh` en `~/ibex-q2`):

```
export PKG_CONFIG_PATH=$HOME/ibex-q2/prefix/share/pkgconfig:$HOME/ibex-q2/prefix/lib/pkgconfig
g++ -std=gnu++11 -O2 -msse3 -frounding-math -I../../q2/src diag.cpp $(pkg-config --cflags ibex-affine ibex) -o diag $(pkg-config --libs ibex-affine ibex)
./diag ../../../benchs/optim/medium/ex8_4_4bis.bch > filas.tsv && python3 analisis.py > analisis.txt
```

## Resultados

Hueco inferior del objetivo completo, como fracción del ancho del rango de f en la caja:

| Escala | `af2` | `sh` | `exact` | `q2` | `q2kn` | `q2pc` |
|---|---:|---:|---:|---:|---:|---:|
| 1 (caja inicial) | 0,59 | 0,02 | 0,02 | 0,55 | 0,27 | 0,37 |
| 0,1 | 0,41 | 0,01 | 0,01 | 0,40 | 0,07 | 0,16 |
| 0,01 | 0,39 | 0,01 | 0,01 | 0,39 | 0,04 | 0,14 |
| 0,003 | 0,39 | 0,01 | 0,01 | 0,38 | 0,04 | 0,14 |

Hueco inferior en valor absoluto: el objetivo cerrado de una vez («junto») frente a la suma de las filas de los 12
cuadrados cerrados uno por uno («por cuadrado»):

| Escala | `sh` | `q2kn` junto | `q2kn` por cuadrado | `q2pc` por cuadrado |
|---|---:|---:|---:|---:|
| 1 | 1,72 | 30,3 | 30,2 | 27,2 |
| 0,1 | 0,00587 | 0,0550 | 0,0255 | 0,0212 |
| 0,03 | 0,000525 | 0,00359 | 0,000923 | 0,000705 |
| 0,01 | 5,82e-05 | 3,57e-04 | 5,96e-05 | 3,98e-05 |
| 0,003 | 5,24e-06 | 3,08e-05 | 4,00e-06 | 2,23e-06 |

Con `Q2_KN_K=6` el cierre junto no cambia (3,58e-03 en la escala 0,03).

## Lectura

- **La diferencia está toda en la cota inferior del cuadrado.** La columna `cheb` de `analisis.txt` aplica el
  cuadrado de Chebyshev al operando que arma `q2` y da exactamente los números de `sh`: los operandos son
  equivalentes y la parte lineal es la misma.
- **En cajas chicas, que es donde trabaja la búsqueda, el problema es cerrar la suma de una vez.** Cada cuadrado
  cerrado por separado iguala a `sh` (escala 0,01) o lo mejora (0,003), pero el cierre del objetivo completo deja
  un hueco 6 a 7 veces mayor que el de `sh`. La matriz suma 12 cuadrados sobre las mismas 5 variables y la búsqueda k-nomial no los
  reconstruye, con k = 3 ni con k = 6. `sh` no tiene ese problema porque cierra cada cuadrado donde aparece.
- **En cajas grandes hay además una pérdida por cuadrado** (30 contra 1,7 en la caja inicial). El cuadrado de un
  operando con parte cuadrática, (L + q)², se guarda como L² en la matriz más un resto 2Lq + q² acotado aparte en
  [−2‖L‖r, 2‖L‖r + r²], con lo que se pierde que el cuadrado completo es ≥ 0. Esa pérdida es de tercer orden en el
  tamaño de la caja y desaparece al achicarla.
- `q2` (término a término) queda igual que `af2`: sin reconocer cuadrados, la cota inferior de (aᵀz)² es
  −(‖a‖₁² − Σaᵢ²) en vez de 0.
- `exact` coincide con `sh` en todo.

## Qué sugiere

No está implementado nada de esto.

1. Recordar los cuadrados que vienen de la expresión, en vez de buscarlos al final en la matriz sumada, y cerrarlos
   con su rango exacto. Como los cierres se intersectan, no puede empeorar lo actual.
2. En el cuadrado de un operando con parte cuadrática, crear el símbolo de error antes de elevar al cuadrado
   ((L + r·z_e)² queda completo en la matriz), para que el cuadrado conserve su cota inferior 0.
