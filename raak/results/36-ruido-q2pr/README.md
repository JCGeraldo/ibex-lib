# Ruido de la búsqueda frente al efecto de `q2pr` (11 de diciembre de 2026)

En `35-q2pr`, `q2pr` cambia las celdas de `q2kn` en 65 instancias: baja en 42 y sube en 23, aunque su fila nunca es
peor. Aquí se mide cuánto de eso es ruido de la búsqueda. Cada una de las 65 instancias se corre con `q2kn` y con
`q2pr`, cada cierre con cinco holguras relativas extra en la fila: 0, 10⁻¹⁴, 10⁻¹³, 10⁻¹², 10⁻¹¹. Una holgura así
no cambia la calidad de la relajación; solo los últimos bits.

| Archivo | Qué es |
|---|---|
| `e1/opt.csv` | Las 650 corridas (120 s, P = 8, una sesión; todas terminan) |
| `analisis.py`, `analisis.txt` | Tablas y el detalle por instancia |
| `holgura.patch` | El cambio de diagnóstico sobre `ibex_LinearizerQuad2.h` (variable `Q2_HOLGURA`); no está en `raak/q2/src` |
| `cfg.txt`, `lista.txt`, `cola.sh`, `cola.log`, `meta.txt` | Configuración |

El binario es el de `~/ibex-q2` (commit `aa96fdba`) con `holgura.patch`; sin la variable da las mismas celdas.

## Resultados

**Cuánto se mueven las celdas solas.** Cociente entre el máximo y el mínimo de las cinco corridas:

| | Sin cambio | Más de 5 % | Más de 20 % | Más de 50 % | Mediana | Máximo |
|---|---:|---:|---:|---:|---:|---:|
| `q2kn` | 6 de 65 | 38 | 18 | 4 | 1,075 | 1,75 |
| `q2pr` | 6 de 65 | 40 | 12 | 5 | 1,079 | 2,33 |

**`q2pr` / `q2kn` en celdas, sobre las 65.**

| | Media geométrica | Baja | Sube |
|---|---:|---:|---:|
| Sin perturbar (lo medido en `35-q2pr`) | 0,953 | 42 | 23 |
| Promedio de las cinco holguras | 0,952 | 48 | 17 |

Por familia, con el promedio: Ibex 0,928 (11), `synl` 0,939 (4), `synq` 0,948 (40), `synt` 1,000 (10).

**Instancia por instancia.** Comparando los rangos de las cinco corridas de cada cierre: `q2pr` queda siempre por
debajo de `q2kn` en 18, siempre por encima en 4 y los rangos se mezclan en 43. Prueba de signos sobre las 22
separadas: p = 0,004.

- De las 23 que subían, 19 se mezclan con el ruido y 4 suben siempre: `ex8_5_1bis` (1 292 → 1 532),
  `schwefel5-abs` (1 246 → 1 340), `schwefel5` (1 280 → 1 316) y `synq_n03_d50_pos_normal_s3` (10 → 18).
- De las 42 que bajaban, 18 bajan siempre (entre ellas `ex8_4_4bis`, `ex6_1_3`, `ex6_1_3bis`, `ex6_1_4`) y 24 se
  mezclan.

## Lectura

- La mejora media de `q2pr` es real y estable: 5 % menos de celdas en las instancias donde cambia algo, con o sin
  perturbación.
- Las subidas son en su mayoría ruido: una holgura de 10⁻¹⁴ mueve las celdas de `q2kn` más de 5 % en 38 de las 65
  instancias y más de 20 % en 18. Un cociente entre dos corridas sueltas no dice nada por debajo de ese tamaño.
- Quedan cuatro subidas reproducibles, de 3 a 19 % (y una de 10 a 18 celdas). En ellas una fila más ajustada da
  un árbol mayor; la causa no está estudiada. Tres no se mueven con la holgura, así que no son sensibles al
  redondeo: la diferencia viene de la fila misma.
- En `synt` el efecto neto de `q2pr` es nulo.
- Para comparar cierres por instancia hace falta repetir con varias perturbaciones y promediar, como aquí.
