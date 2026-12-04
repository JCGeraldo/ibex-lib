# 27 · Cierre riguroso por bloques producto (`q2pc`, `q2full`)

3 de diciembre de 2026. Segunda etapa del rigor en punto flotante de las formas de grado 2: el cierre por
bloques producto deja el margen de 10⁻¹³ y pasa a calcular el residuo y el rango de cada bloque con redondeo
hacia fuera (`raak/q2/doc/DISENO_RIGOR.md`, sección 8.1). Con esto los cuatro cierres son rigurosos. Aquí
están las pruebas del cierre y la comparación con el código de origen (`rilianx/raa-affine-arithmetic`
`13898ab2`), todo en una sesión con 8 procesos.

## Pruebas del cierre

`raak/q2/scripts/prueba_contencion.sh` (ampliado; salida en `prueba_contencion.txt`): 1 530 corridas, 1 489 sin
fallas, ninguna con fallas, 41 sin terminar en 120 s (los sistemas de 500 a 1000 variables). 15 minutos.

**Cota de los bloques frente a su referencia** (`test_q2_cierre`, nueva). La referencia es la misma expresión,
suma de los rangos de los bloques más el residuo término a término, calculada en precisión cuádruple.

| Matrices H | Configuración | Matrices | Bloques | Cota por dentro de la referencia | Exceso / ancho, máximo | Puntos fuera de la cota |
|---|---|---|---|---|---|---|
| Aleatorias | pares (`q2pc`) | 20 000 | 73 235 | 0 | 2,2·10⁻¹⁴ | 0 de 400 000 |
| Aleatorias | con triples (`q2full`) | 20 000 | 358 225 | 0 | 2,2·10⁻¹⁴ | 0 de 400 000 |
| De 299 sistemas | pares | 258 999 | 52 293 | 0 | 8,4·10⁻¹⁴ | 0 de 2,59 millones |
| De 299 sistemas | con triples | 258 999 | 144 749 | 0 | 8,4·10⁻¹⁴ | 0 de 2,59 millones |

- «Exceso / ancho» es cuánto sobresale la cota rigurosa de la referencia, relativo al ancho de la cota.
- Las matrices aleatorias incluyen sumas de productos, cuadrados, factores casi paralelos y escalas de 10⁻¹⁰⁰ a
  10¹⁰⁰.
- **Control.** La cota en dobles de `prodk_interval`, sin margen, queda por dentro de la referencia en el 46 %
  de las matrices aleatorias (9 116 de 20 000) y en el 35 % de las de los sistemas. En 762 de 100 000 puntos
  el valor de zᵀHz queda fuera de esa cota. El margen de 10⁻¹³ era lo que la sostenía.
- En 51 matrices (todas de `Trigexp2`) la cota no es finita por desbordamiento de la forma; ahí el cierre se
  queda con el rango término a término.

**Contención nodo por nodo con la fila cerrada por bloques** (`test_q2_contencion`, cierre 2): 297 sistemas,
128 millones de comprobaciones con intervalos y 2,6 millones de filas, ninguna falla. El sistema artificial
`q2_funciones.bch` pasa con los cuatro cierres.

## Rigurosa frente a sin modificar

221 problemas de optimización a 30 s y 17 sistemas a 120 s (`e1/`), semilla 42. Configuraciones en `cfg-*.txt`:
`q2pc` y `q2full` con el binario de origen (`_ref`) y con el riguroso (`_rig`), más `q2kn_rig`.

- Ninguna inconsistencia de óptimos entre las cinco configuraciones.
- Resueltas de 221: `q2pc` 183 y 182 (sin modificar y rigurosa), `q2full` 171 y 171. La que cambia,
  `synq_n10_d90_pos_normal_s3`, termina en 29,4 s con la versión sin modificar.
- Sistemas: mismo estado en los 17 y las mismas soluciones en los 11 que terminan.

| Rigurosa / sin modificar | `q2pc` | `q2full` |
|---|---|---|
| Celdas, optimización (resueltas por ambas) | 1,008 (182) | 1,004 (171) |
| Pares con las mismas celdas | 86 de 182 | 85 de 171 |
| Celdas, sistemas | 1,000 (11) | 1,000 (11) |
| Tiempo por celda, optimización, instancias de al menos 1 s | 1,05 (64) | 1,02 (68) |
| Tiempo por celda, sistemas | 1,005 (9) | 1,011 (9) |

Tiempo por celda por familia: `q2pc` 1,03 (`fqf`), 1,03 (Ibex), 1,04 (`synl`), 1,07 (`synq`), 1,06 (`synt`);
`q2full` 1,05, 1,01, 1,01, 1,03, 0,99.

Las mayores diferencias de celdas son de las instancias que ya se sabía que son ruidosas
(`26-rigor-q2`): `ex5_2_2_case3` 22 y 56, `alkyl` 24 336 y 14 066, `alkylbis` 8 106 y 11 988.

## Entre cierres (versión rigurosa, 30 s, misma sesión)

| | Resueltas de 221 | Celdas frente a `q2kn` | Tiempo frente a `q2kn` |
|---|---|---|---|
| `q2kn` | 187 | 1 | 1 |
| `q2pc` | 182 | 1,008 (181) | 1,48 |
| `q2full` | 171 | 0,907 (170) | 2,38 |

- Celdas de `q2pc` frente a `q2kn` por familia: `fqf` 0,914, `synq` 0,951, `synl` 0,967, `synt` 0,978, Ibex
  1,407. El valor de Ibex lo ponen `alkyl` y `alkylbis`, bimodales (58 y 90 celdas con `q2kn`, 14 066 y 11 988
  con `q2pc`).
- En las instancias de al menos 1 s, `q2pc` cuesta 1,6 veces `q2kn` por celda (3,1 en `synq`) y `q2full` 4,1
  veces.
- A 30 s el cierre k-nomial resuelve más que los dos de bloques producto. Falta ver los límites largos.

## Archivos

`cola.sh` y `cola.log` (la cola y su avance), `meta.txt` (binarios), `lista-*.txt`, `analisis.py` genera
`analisis.txt`. Salida cruda y binarios congelados en `~/ibex-local/results/q2pc-rigor-20261203/`.
