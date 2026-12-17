# Dominancia diagonal por SDP, en la raíz y en las subcajas (16 de diciembre de 2026)

Medición fuera del solver de la idea de acotar el resto zᵀQz con una forma diagonal, zᵀQz ≤ Σ dᵢzᵢ² con D − Q
semidefinida positiva (y lo simétrico por abajo), resolviendo la SDP una sola vez en la caja raíz y reutilizando d
en las subcajas. Responde lo que quedaba abierto después de `39-reuso-bloques`: cuánto mejor es el certificado de
la SDP que el k-nomial, y cuánto se pierde al reutilizar el de la raíz.

Se usan las mismas 282 funciones puramente cuadráticas de `synq` y `fqf` y las mismas 28 200 subcajas de
`39-reuso-bloques` (caminos de 2 a 40 bisecciones desde la raíz, al azar o concentradas en un tercio de las
variables), más la caja raíz de cada función. En una función puramente cuadrática la matriz en las variables no
cambia con la caja, así que una d de la raíz, reescalada (dᵢ (rᵢ/r0ᵢ)²), es válida en cualquier subcaja.

| Archivo | Qué es |
|---|---|
| `cajas.cpp`, `cajas.tsv.gz` | Las subcajas, con sus radios y las cotas rigurosas término a término, k-nomial y k-nomial reutilizado |
| `sdp.py` | Las SDP, con un método de barrera propio en numpy (sin dependencias), y las tablas (`--tabla`) |
| `sdp.tsv.gz`, `analisis.txt` | Cotas por subcaja y tablas |

Las cotas de la SDP están en dobles, sin redondeo dirigido: es una medición. Las del k-nomial son las rigurosas.
En el ejemplo x² + y² + xy sobre [−1, 1]² la SDP da [0, 3], el rango exacto.

Variantes:

- `sdp`: la SDP resuelta en la subcaja. Es el techo de la dominancia diagonal.
- `raiz`: la d de la raíz reescalada. `raiz+`: la mejor de m + 1 d de la raíz (la uniforme y, para cada variable,
  una calculada con esa variable pesada 1/16, como si se fuera a bisectar dos veces).
- `raiz&kn`, `raiz+&kn`: las anteriores intersectadas con el k-nomial de la subcaja. Es la propuesta: SDP en la raíz
  más `q2kn`.

## Resultados

Ancho del resto dividido por el del k-nomial buscado en la subcaja (media geométrica; menos de 1 es mejor que
`q2kn`):

| `synq` | `sdp` | `raiz` | `raiz+` | `raiz&kn` | `raiz+&kn` |
|---|---:|---:|---:|---:|---:|
| Caja raíz | 0,737 | 0,737 | 0,737 | 0,737 | 0,737 |
| 2 bisecciones | 0,742 | 0,793 | 0,778 | 0,781 | 0,770 |
| 5 | 0,749 | 0,868 | 0,813 | 0,829 | 0,798 |
| 10 | 0,761 | 1,023 | 0,890 | 0,894 | 0,846 |
| 20 | 0,779 | 1,241 | 1,033 | 0,937 | 0,898 |
| 40 | 0,806 | 1,706 | 1,337 | 0,966 | 0,938 |

| `fqf` | `sdp` | `raiz` | `raiz+` | `raiz&kn` | `raiz+&kn` |
|---|---:|---:|---:|---:|---:|
| Caja raíz | 0,707 | 0,707 | 0,707 | 0,707 | 0,707 |
| 2 bisecciones | 0,712 | 0,732 | 0,727 | 0,727 | 0,723 |
| 5 | 0,720 | 0,770 | 0,752 | 0,756 | 0,744 |
| 10 | 0,733 | 0,829 | 0,789 | 0,794 | 0,773 |
| 20 | 0,761 | 0,993 | 0,894 | 0,864 | 0,836 |
| 40 | 0,798 | 1,201 | 1,043 | 0,919 | 0,895 |

(Bisecciones al azar; con las concentradas los números son parecidos, `analisis.txt`.)

- Lo que se pierde por no resolver la SDP en la subcaja (`raiz` / `sdp`): 1,07 a 2 bisecciones, 1,38 a 10 y 2,06 a
  40 en `synq`; 1,03, 1,15 y 1,52 en `fqf`.
- La ganancia crece con el número de variables: en `synq`, `sdp` / k-nomial es 0,93 con 2 o 3 variables y 0,72 con 9
  o 10; en `fqf`, 0,70 con 11 a 20.
- La intersección `raiz&kn` es más de 5 % mejor que el k-nomial en el 55 % de las subcajas de `synq` y el 60 % de
  `fqf`; con la SDP resuelta en la subcaja, en el 89 % y el 82 %.

## Lectura

- **La SDP tiene margen real sobre el k-nomial:** el resto queda entre 19 y 29 % más angosto, en la raíz y en las
  subcajas. Es más de lo que el k-nomial le gana al término a término (10 a 16 %).
- **El certificado de la raíz no se sostiene al bajar.** A diferencia de los bloques k-nomiales, que perdían 2 %, la
  d de la raíz ya no mejora al k-nomial a las 10 bisecciones en `synq` y queda 1,7 veces peor a las 40. La d
  óptima depende de las proporciones de la caja, y la bisección las cambia.
- **Intersectada con `q2kn`, la ganancia se va gastando:** de 26 % en la raíz a 11 % a las 10 bisecciones y 3 % a
  las 40 (`synq`); en `fqf`, de 29 % a 21 % y 8 %. Con varias d de la raíz mejora algo (15 % y 6 % en `synq`).
- Un solver baja mucho más que 40 bisecciones en total, así que la SDP solo en la raíz ayudaría en la parte alta
  del árbol. Para conservar el margen habría que volver a resolverla (o actualizar d) al bajar, que es otro costo.
- Vale solo para restricciones puramente cuadráticas, y no dice nada de las celdas: en `ex8_4_4bis` una fila 3,7
  veces más ajustada bajó las celdas 0,6 % (`37-simbolo-cuadrado`).

## Antecedente

Resolver una SDP en la raíz y reutilizarla en los nodos es el esquema de MIQCR (Billionnet, Elloumi y Lambert,
2016) y de QIBEX (Elloumi, Lambert, Neveu y Trombettoni, J. Global Optim. 91, 2025), que lo montan sobre IbexOpt con
una relajación cuadrática convexa resuelta en cada nodo. Notas de lectura en `~/ibex-local/paper/notas`.
