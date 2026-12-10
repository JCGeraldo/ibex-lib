# Líneas base del artículo de la multiplicación exacta: S⁺ y E (10 de diciembre de 2026)

El artículo «Exact multiplication of reduced affine forms» (repositorio `rilianx/exact-raf`) compara contra S⁺,
que es fAF2 con el cuadrado de Chebyshev, y propone E, el rango exacto de toda la parte no lineal del producto.
Aquí se agregan las dos a nuestra compilación (sus parches 0018 a 0021, copiados en `raak/q2/patches`) y se corren
junto a los cierres de `q2`. Nombres: `af2` = S, `splus` = S⁺ (`IBEX_AF2_SQR=cheb`), `sh` = SH, `exact` = E.

| Archivo | Qué es |
|---|---|
| `e1/opt.csv` | `synp` del artículo (18 productos de dos cuadráticas), 60 s, ocho variantes |
| `e2/opt.csv` | 26 instancias reales con productos compuestos que no estaban en nuestro conjunto, 300 s, seis variantes |
| `e3/opt.csv` | Los 221 problemas, 60 s: `splus`, `sh`, `exact`, `q2kn` |
| `analisis.py`, `analisis.txt` | Tablas; argumentos: CSV de `29-sh-largo`, de `33-q2sq` y `table5_interleaved.csv` de exact-raf |
| `comparar_recorrido.cpp` | Encierro del producto antes y después del parche 0019, sobre 200 000 productos aleatorios |
| `cfg-*.txt`, `lista-*.txt`, `ibexopt-splus.sh`, `cola.sh`, `cola.log`, `meta.txt` | Configuración y cola (1 h 24 min, P = 8, una sesión, un binario) |

Las 26 instancias de `e2` son las del manifiesto del artículo en que fAF2 queda más de 10 % más ancho que E en al
menos 10 % de los productos (contadores de su carpeta `sdiag`) y que no teníamos. Ocho vienen de
`coconutbenchmark-library2`, que en este repo está en formato `.nl`; se usaron las conversiones a `.bch` de
`~/ibex-local/instancias/coconut`, con el mismo md5 que su manifiesto.

## Comprobaciones

- Los cuatro parches se aplican en cadena sin conflicto. `affine_containment_check` (2000 funciones por familia):
  0 violaciones.
- `q2kn` da las mismas celdas que en `29-sh-largo` en las 190 instancias que resuelve en 60 s.
- **`sh` no queda idéntico.** El parche 0019 cambia el orden de las operaciones del recorrido. Sobre 200 000
  productos aleatorios (`comparar_recorrido.cpp`) el intervalo de SH cambia en el 14 % de los casos, en a lo más
  2·10⁻¹⁵ de su ancho. Con eso, las celdas de `sh` cambian en 47 de las 162 instancias que resuelve en 60 s:
  media geométrica 0,992, 18 cambian más de 5 % y 8 más de 20 % (`alkylbis` 30 378 → 12 558, `bearing`
  32 788 → 15 482, `launch` 228 → 364, `synt_n08_d90_s3` 12 922 → 17 604). `alkyl` pasa de 80 celdas a terminar
  sin alcanzar la precisión (1,004·10⁻⁶ relativa). Es la sensibilidad que el propio artículo describe; el promedio
  se conserva, las instancias sueltas no.

## Resultados

**`synp` (60 s, 18 instancias, todas resueltas por todas; la mayor usa 1 900 celdas).** Celdas frente a S⁺, media
geométrica:

| `af2` | `splus` | `sh` | `exact` | `q2` | `q2kn` | `q2sq` | `q2pc` |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1,000 | 1 | 0,837 | 0,788 | 0,603 | 0,534 | 0,534 | 0,524 |

El artículo publica 0,83 y 0,79 para SH y E.

**Los 221 problemas (60 s).**

| | `splus` | `sh` | `exact` | `q2kn` |
|---|---:|---:|---:|---:|
| Resueltas | 144 | 162 | 161 | 190 |
| `synq` (78) | 43 | 55 | 55 | 78 |

Sobre las 143 que resuelven las cuatro, celdas / tiempo (media geométrica):

| | Todas | `fqf` | Ibex | `synl` | `synq` | `synt` |
|---|---:|---:|---:|---:|---:|---:|
| `sh` / `splus` | 0,617 / 0,665 | 1,001 | 1,010 | 0,645 | 0,287 | 0,685 |
| `exact` / `sh` | 0,981 / 0,985 | 1,000 | 0,981 | 0,987 | 0,997 | 0,902 |
| `q2kn` / `splus` | 0,286 / 0,312 | 0,607 | 0,736 | 0,544 | 0,046 | 0,617 |
| `q2kn` / `sh` | 0,463 / 0,470 | 0,607 | 0,728 | 0,844 | 0,159 | 0,901 |
| `q2kn` / `exact` | 0,472 / 0,477 | 0,607 | 0,742 | 0,855 | 0,160 | 0,999 |

- S⁺ difiere de `af2` solo en `ex8_4_4bis` (120 168 → 10 294) y `himmel16` (4 186 → 4 058), de las 144 comunes. En
  nuestro conjunto, comparar contra `af2` o contra S⁺ da casi lo mismo.
- E mejora a SH en `synt` (10 % menos de celdas, 11 instancias con menos y 2 con más) y es ruido en el resto, como
  en el artículo. En `synt` esa mejora alcanza a `q2kn`: 0,999.

**Las 26 instancias nuevas (300 s).**

- 13 son triviales o chicas y las resuelven todas (`hs088` y `ex14_2_4`, con excepciones por precisión). Sobre las
  11 comunes, `q2kn` / `splus` = 0,999 en celdas: sin ventaja.
- Las otras 13 no las resuelve ninguna variante en 300 s. La mejor cota inferior al corte es de un cierre de `q2`
  en 5 (`ex6_2_5`, `ex6_2_7`, `ex6_2_13`, `water`, `water1-abs`), de una aritmética afín en 5 (`hs090`, `hs111`,
  `hs112`, `water-abs`, `water1`) e igual en 3. `q2kn` pierde con claridad en `hs111` (−406 contra −330 de `sh`).
- `hs088` tiene una expresión de 159 KB: `q2kn` tarda 79 ms por linealización, `q2sq` 146 ms y `sh` 8 ms. El
  1,3 % de costo adicional de `q2sq` medido en `33-q2sq` no vale para expresiones enormes.

## Lectura

- La ventaja de `q2kn` se mantiene con las líneas base del artículo: frente a E usa 0,47 de las celdas y del
  tiempo, y resuelve 190 contra 161 en 60 s. Se concentra en `synq` y `fqf`; en `synt` empata con E.
- Las instancias reales nuevas no agregan evidencia a favor: donde todos terminan no hay diferencia, y donde
  nadie termina las cotas se reparten.
- Las comparaciones instancia por instancia en las familias sensibles (`alkyl`, `alkylbis`, `bearing`, `launch`)
  no son confiables: una perturbación de 10⁻¹⁵ las mueve más que la diferencia entre aritméticas.
