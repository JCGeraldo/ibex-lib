# `ex8_4_4bis` con `q2kn` y k = 3 a 6 (9 de diciembre de 2026)

En el barrido `29-sh-largo`, `sh` resuelve `ex8_4_4bis` con 10 294 celdas y `q2kn` con 17 368. El objetivo es una
suma de cuadrados de expresiones compuestas, `(x14/exp(x15*ln(c)) + x13 - 5)^2 + ...`, y el artículo «Exact
multiplication of reduced affine forms» atribuye la ganancia en esta instancia al cuadrado de Chebyshev (117 116
nodos con el cuadrado de fAF2, 10 096 con el de Chebyshev). Hipótesis a probar: `q2kn` pierde porque sus bloques
de k = 3 símbolos no alcanzan a cubrir cuadrados con más símbolos, y un k mayor cierra la diferencia.

Seis corridas en una misma sesión, en paralelo, con el binario congelado el 3 de diciembre (`meta.txt`), límite
de 900 s, `--lr=art`. `bash correr.sh` las repite.

| Corrida | Celdas | Tiempo (s) | ms por celda |
|---|---:|---:|---:|
| `sh` | 10 294 | 6,16 | 0,60 |
| `exact` | 10 294 | 6,07 | 0,59 |
| `q2kn`, `Q2_KN_K=3` | 17 368 | 15,52 | 0,89 |
| `q2kn`, `Q2_KN_K=4` | 16 750 | 15,42 | 0,92 |
| `q2kn`, `Q2_KN_K=5` | 16 502 | 15,48 | 0,94 |
| `q2kn`, `Q2_KN_K=6` | 16 502 | 15,72 | 0,95 |

Todas terminan con el mismo óptimo dentro de la precisión (0,212459).

## Lectura

- La hipótesis no se confirma: subir k de 3 a 6 baja las celdas un 5 % y la diferencia con `sh` (1,6 veces) sigue.
  Con k = 5 y k = 6 el resultado es idéntico.
- `exact` da exactamente las celdas y las cotas de `sh`: en esta instancia la multiplicación E no cambia nada.
- `q2kn` cuesta 1,5 veces más por celda que `sh` aquí, con cualquier k.
- Queda sin explicar por qué `q2kn` pierde. Sin comprobar: al sumar los cuadrados en una sola matriz se pierde
  cuál era cada cuadrado, y la búsqueda de bloques no los reconstruye; `sh` acota cada cuadrado por separado con
  cota inferior 0. Para comprobarlo hay que comparar el intervalo del objetivo en la caja inicial con cada cierre.
