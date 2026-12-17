# Los cierres de `q2` en las nueve funciones de Skalna y Hladík (16 de diciembre de 2026)

Skalna y Hladík (2017, tabla 3) miden sus multiplicaciones acotando el rango de nueve funciones de prueba, y el
artículo «Exact multiplication of reduced affine forms» repite la medición con S, SH y E (su tabla 2). Aquí se
agregan los seis cierres de `q2` sobre las mismas funciones y cajas. La medida es la de ellos: la sobrestimación
(1 − ancho verdadero / ancho de la cota) · 100; 0 es el rango exacto.

| Archivo | Qué es |
|---|---|
| `q2rango.cpp` | Rango de la forma de grado 2 del objetivo de un `.bch` en su caja, con cada cierre |
| `comparar.py`, `comparar.txt` | La comparación; toma las funciones, los rangos verdaderos y las cifras de S, SH y E de `rilianx/exact-raf` (`experiments/sh_benchmark.py`, `results/sh_benchmark.json`) |
| `bch/` | Las funciones en Minibex, con las potencias como productos (`_prod`) y con `^` (`_pot`) |

```
export PKG_CONFIG_PATH=$HOME/ibex-q2/prefix/share/pkgconfig:$HOME/ibex-q2/prefix/lib/pkgconfig
g++ -std=gnu++11 -O2 -msse3 -frounding-math -I../../q2/src q2rango.cpp $(pkg-config --cflags ibex-affine ibex) -o q2rango $(pkg-config --libs ibex-affine ibex)
python3 comparar.py ~/ibex-local/exact-raf ./q2rango
```

## Resultados

Sobrestimación en porcentaje, con las potencias como productos repetidos, que es como las evalúan S, SH y E:

| Función | S | SH | E | `q2` | `q2kn` | `q2pc` | `q2sq` | `q2pr` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| f1 Beale | 49,9 | 49,1 | 48,8 | 4,2 | 1,2 | 1,2 | 1,2 | 1,2 |
| f2 Booth | 35,8 | 19,9 | 19,9 | 24,8 | 19,9 | 0,6 | 19,9 | 19,9 |
| f3 Colville | 36,6 | 33,2 | 13,6 | 26,6 | 22,4 | 22,4 | 22,4 | 22,4 |
| f4 Dixon (n = 5) | 36,6 | 33,1 | 13,6 | 23,2 | 22,4 | 18,5 | 22,4 | 22,4 |
| f5 Goldstein–Price | 99,1 | 98,6 | 98,1 | 98,8 | 98,8 | 98,8 | 98,8 | 98,8 |
| f6 Leon | 39,1 | 28,4 | 24,4 | 28,2 | 24,4 | 24,2 | 24,4 | 24,4 |
| f7 Matyas | 32,4 | 32,4 | 32,4 | 32,4 | 0,0 | 0,0 | 0,0 | 0,0 |
| f8 Rosenbrock (n = 4) | 47,5 | 36,0 | 32,3 | 37,9 | 32,3 | 27,9 | 32,3 | 32,3 |
| f9 Six-hump camel | 57,4 | 39,9 | 39,9 | 52,7 | 52,6 | 46,1 | 52,6 | 46,9 |

`q2full` da lo mismo que `q2pc` salvo en la primera decimal (`comparar.txt`). El rango verdadero queda dentro de
todas las cotas.

Con las potencias escritas con `^` (x^k con k ≥ 3 se trata como función linealizada) cambian dos: Beale sube a 47
con todos los cierres y Six-hump camel baja a 30,7.

## Lectura

- **Gana con claridad donde hay cancelación entre productos:** Beale (1,2 contra 48,8 de E) y Matyas (exacto contra
  32,4). Booth, solo con los bloques producto (0,6 contra 19,9).
- **Empata** en Leon, Rosenbrock y Goldstein–Price.
- **Pierde con E en Colville y Dixon** (22,4 contra 13,6). Las dos tienen cuadrados (xᵢ² − xⱼ)² de un operando cuya
  parte cuadrática domina y está lejos de cero. Es el mejor caso de E, y un punto débil nuestro: el cuadrado trata
  el símbolo que reemplaza a xᵢ² como independiente de xᵢ.
- **La escritura importa:** en Beale conviene x·x·x y en Six-hump camel conviene x^6. Expandir siempre las potencias
  chicas no es una mejora segura.
- Es una medición en la caja inicial, con cajas grandes. No dice nada de las celdas.
