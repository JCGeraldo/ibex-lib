# Cierre conjunto de productos y funciones de dominio ancho (17 de diciembre de 2026, experimental)

**Decidido el 22 de diciembre de 2026:** `Q2_PR_LIN` queda activo por omisión en `q2pr` (`Q2_PR_LIN=0` lo apaga),
`Q2_FLAT` sigue apagada como opción y `Q2_PR_SYM` se sacó del código. Para reproducir las corridas con `Q2_PR_SYM`
usar el commit `f7a370f2`.

Tres opciones nuevas de `q2`, rigurosas y apagadas por omisión (sin las variables la salida es idéntica byte a byte a
la de `42-grosor-filas`). Diseño en `q2/doc/DISENO_RIGOR.md`, sección 8.7. **Queda por decidir si se activa alguna.**
Todas las pruebas son de la tarde, con otros procesos corriendo: lo que vale son las celdas; los tiempos son
indicativos.

## De dónde sale

El pendiente era: «el producto de una variable por una función de esa variable cuando el factor arrastra parte
cuadrática (`schwefel5`); idea sin implementar: el mismo cierre conjunto para los productos anotados de `q2pr`, que es
de donde E saca su ventaja en `synt`». Se implementó ese cierre y, al probarlo, apareció que el diagnóstico de
`schwefel5` estaba mal: la pérdida no viene del producto sino del seno sobre un dominio ancho. De ahí la tercera
opción.

| Variable | Qué hace | Cierres |
|---|---|---|
| `Q2_PR_LIN=1` | Acota cada producto anotado junto con los términos lineales de un símbolo de error propio de cada factor (cuatro esquinas, dos recorridos del zonotopo). Es lo que hace la multiplicación E | `q2pr` |
| `Q2_PR_SYM=2` o `3` | Reduce a forma afín el operando con parte cuadrática antes de un producto (2: solo si el resto domina; 3: siempre) | `q2pr` |
| `Q2_FLAT=1` | En una función, si el intervalo f(dominio) es más angosto que lo que daría la linealización, guarda el intervalo (pendiente 0) | todos |

## Validez

- `test_prlin.cpp` (`test_prlin.txt`): 20 000 matrices al azar con uno o dos productos anotados. Con `Q2_PR_LIN=1`,
  ninguna falla de contención contra muestreo, ninguna cota peor que sin la opción, 11 957 mejores (ganancia media
  0,060 del ancho). Sin la variable las dos cotas coinciden en las 20 000.
- `test_q2_contencion` con las opciones (`contencion.sh`, `contencion.txt.gz`), tres combinaciones (`Q2_PR_LIN=1
  Q2_FLAT=1`; lo mismo con `Q2_PR_SYM=3`; y todas las opciones experimentales a la vez, incluidas las de 8.5 y 8.6):
  696 corridas sin fallas en cada una. Otras 18 no terminan en el límite de 90 s: son los nueve sistemas de 500
  variables o más, con los dos cierres.
- La corrida de `filas` sin variables reproduce byte a byte `42-grosor-filas/filas.tsv.gz`.

## En funciones sueltas (`tabla_ops.txt`)

Grosor de la fila del objetivo en la caja inicial (`operadores/*.bch`, `tabla_ops.sh`):

| Función | Caja | E | `q2pr` hoy | `PR_LIN` | `FLAT` | las dos | más `PR_SYM=3` |
|---|---|---:|---:|---:|---:|---:|---:|
| cos(x₁)·exp(x₂) | [0,5; 2] | 5,086 | 5,376 | **5,086** | 5,376 | 5,086 | 5,086 |
| sin(x₁)·sin(x₂) | [0,5; 2] | 0,5665 | 0,6538 | **0,5665** | 0,6538 | 0,5665 | 0,5665 |
| cos(0,2x₁)·exp(−0,2x₁−0,9x₂) | [−1, 1] | 0,7361 | 0,7430 | **0,7361** | 0,7430 | 0,7361 | 0,7361 |
| x₁²·sin(x₂) | [0,5; 2] | 2,217 | 2,409 | 2,409 | 2,409 | 2,409 | **2,217** |
| (x₁x₂)·exp(x₁) | [0,5; 2] | 15,75 | 17,25 | 17,25 | 17,25 | 17,25 | **15,75** |
| sin(√√(x₁²)) | [−500, 500] | 2 | 2,796 | 2,796 | **2** | 2 | 2 |
| x₁·sin(√√(x₁²)) (término de `schwefel5`) | [−500, 500] | 1 000 | 1 398 | 1 398 | **1 000** | 1 000 | 1 000 |
| √(x₁²) | [−500, 500] | 625 | 625 | 625 | **500** | 500 | 500 |
| 1/(1+10⁻⁴(x₁²+x₂²))² | [−100, 100] | 1,444 | 1,444 | 1,444 | **0,889** | 0,889 | 0,889 |

- `Q2_PR_LIN` reproduce exactamente la fila de E en el producto de dos funciones.
- Si un factor tiene parte cuadrática hace falta además `Q2_PR_SYM=3` para llegar a E.
- El término de `schwefel5` no cambia con las opciones de productos: `sin(√√(x²))` solo ya mide 2,80 contra 2. Lo
  arregla `Q2_FLAT`. La nota de `42-grosor-filas` quedó corregida.

## Grosor de las filas (`comparar_filas.txt`)

Las 512 rutas de `42-grosor-filas`: 33 581 filas no lineales en 435 instancias, en la caja inicial y tras 5, 10 y
20 bisecciones al azar. Cociente contra `q2pr` sin opciones; la última columna cuenta instancias con la fila de
`q2pr` más angosta que la de E, igual (± 5 %) o más gruesa.

| Opciones | Filas más angostas | Filas más gruesas | Cociente por instancia, entre las que cambian | Frente a E |
|---|---:|---:|---:|---:|
| ninguna | | | | 202 / 222 / 11 |
| `Q2_PR_LIN=1` | 1 690 en 57 instancias | 0 | 0,993 | 204 / 221 / 10 |
| `Q2_FLAT=1` | 2 946 en 75 | 15 en 8 (la peor, +6,8 %) | 0,811 | 233 / 201 / 1 |
| las dos | 3 890 en 96 | 9 en 5 | 0,844 | 237 / 198 / 0 |
| las dos más `Q2_PR_SYM=2` | 3 898 en 101 | 842 en 83 (`fqf`, hasta +59 %) | 0,950 | 211 / 222 / 2 |
| las dos más `Q2_PR_SYM=3` | 4 182 en 110 | 4 013 en 136 (`hs070`, 22 veces) | 1,036 | 165 / 257 / 13 |

- `Q2_PR_LIN` nunca engruesa una fila; la ganancia es chica (la mayor, `ex7_3_2`, 0,905).
- `Q2_FLAT` es la que más mueve: `modele_opti` 0,35, `chem` 0,45, `water` 0,45, `schaffer` 0,53, `griewank` 0,54,
  `pentagon` 0,55, `hs101` y `hs103` 0,63. Con `q2kn` pasa lo mismo (frente a E, de 196 / 215 / 24 a 227 / 197 / 11).
  Puede engrosar un poco una fila porque el criterio es local: guardar el intervalo corta la dependencia con el
  operando, que más arriba podía cancelarse.
- El efecto de `Q2_FLAT` no es solo de la caja inicial: tras 20 bisecciones todavía cambia el 6,9 % de las filas, con
  cociente 0,56 entre las que cambian.
- `Q2_PR_SYM` engruesa más filas de las que mejora: perder el término C·Q exacto cuesta más que lo que gana el cierre.

## En el solver

`cola.sh`: IbexOpt con `--lr=art`, 300 s, 6 procesos. Configuraciones en `cfg-opt.txt` (`meta.txt` dice qué
variables usa cada una; `q2pr_todo` es `Q2_PR_LIN=1 Q2_FLAT=1 Q2_SLOPE=6`). Resúmenes en `analisis_e1.txt` y
`analisis_e2.txt`.

**`synt` y `synl`** (48 instancias, 46 resueltas por todas; celdas, media geométrica):

| | `synt` (22), contra `q2pr` | `synt`, contra E | `synl` (24), contra E |
|---|---:|---:|---:|
| `q2kn` | 0,987 | 0,931 | 0,700 |
| `q2pr` | 1 | 0,943 | 0,693 |
| `q2pr` + `PR_LIN` | 0,952 | 0,898 | 0,693 |
| `q2pr` + `PR_LIN` + `FLAT` | 0,940 | 0,886 | 0,693 |
| lo anterior + `PR_SYM=3` | 0,902 | 0,851 | 0,694 |

En `synl` nada cambia. En `synt` cambian 14 de 22 con `Q2_PR_LIN`.

**Conjunto del artículo** (las 215 resolubles en 300 s; 208 resueltas por todas):

| | Resueltas | Celdas contra `q2pr` | Celdas contra E | Gana / empata / pierde contra E |
|---|---:|---:|---:|---:|
| E | 212 | 1,157 | 1 | |
| `q2kn` | 213 | 1,011 | 0,874 | 60 / 112 / 38 |
| `q2kn` + `FLAT` | 213 | 1,008 | 0,871 | 62 / 112 / 36 |
| `q2pr` | 214 | 1 | 0,864 | 62 / 119 / 30 |
| `q2pr` + `PR_LIN` | 213 | 0,997 | 0,862 | 64 / 117 / 29 |
| `q2pr` + `PR_LIN` + `FLAT` | 213 | 0,997 | 0,861 | 65 / 117 / 28 |
| lo anterior + `PR_SYM=3` | 211 | 1,139 | 0,984 | 41 / 134 / 34 |
| `q2pr` + `PR_LIN` + `FLAT` + `SLOPE=6` | 214 | 0,992 | 0,857 | 71 / 109 / 31 |

- `Q2_PR_LIN` cambia las celdas en 12 de 213 instancias. La que importa es `ex7_2_3`: 27 544 → 18 962 (E: 17 532);
  con la regla de pendiente además, 13 792. Era una de las tres pérdidas estables frente a E.
- `Q2_FLAT` cambia 15 de 213, la mayoría en menos de 1 %. `chem`, donde la fila medida en `comparar_filas.txt`
  queda a la mitad, usa exactamente las mismas celdas. `schwefel5` tampoco cambia (1 316 con `q2pr`; E 1 516).
- `Q2_PR_SYM=3` es dañina: `alkyl` pasa de 58 a 42 670 celdas, `dualc5` de 4 764 a 50 486, y se resuelven tres menos.
- La instancia que `q2pr` + `PR_LIN` «pierde» es `ex7_3_2`: termina con precisión relativa 1,002·10⁻⁶ en vez de
  10⁻⁶, con cota válida. Con una holgura de 10⁻¹⁴ en la fila termina normal (`ex7_3_2_holguras.txt`). Es el mismo
  estado que tiene E en `alkyl` y `hs088`.
- Ninguna inconsistencia de óptimo entre configuraciones.

**Ruido de la búsqueda** (`ruido/`): cinco holguras de la fila en las diez instancias que más cambian, `q2pr` sin
opciones, con `PR_LIN` y con `PR_LIN` + `FLAT`. Mínimo / mediana / máximo de celdas:

| Instancia | sin opciones | `PR_LIN` | `PR_LIN` + `FLAT` |
|---|---:|---:|---:|
| `synt_n08_d50_s1` | 912 / 1 008 / 1 182 | 858 / 882 / 888 | 760 / 824 / 832 |
| `synt_n08_d50_s3` | 3 854 / 4 032 / 4 298 | 3 276 / 3 330 / 3 994 | 3 272 / 3 550 / 4 004 |
| `synt_n08_d90_s3` | 9 614 / 11 974 / 15 706 | 9 970 / 10 570 / 12 600 | 9 788 / 12 380 / 12 860 |
| `synt_n10_d50_s2` | 6 838 / 6 944 / 7 246 | 6 792 / 6 928 / 6 978 | 6 882 / 6 900 / 7 182 |
| `ex7_2_3` | 24 484 / 27 544 / 35 706 | 16 464 / 20 306 / 25 752 | 16 464 / 18 906 / 22 812 |
| `ex14_1_7` | 20 620 / 24 532 / 27 326 | 16 462 / 20 964 / 25 210 | 16 464 / 21 274 / 25 210 |
| `concon` | 1 582 / 2 362 / 2 634 | igual | 1 540 / 1 658 / 3 220 |
| `ex14_2_4` | 1 284 / 1 840 / 4 132 | igual | 1 778 / 2 248 / 4 678 |
| `hs104` | 2 202 / 2 266 / 2 310 | 2 222 / 2 568 / 2 636 | 2 100 / 2 284 / 2 574 |
| `ex7_2_8` | 2 706 / 2 882 / 3 072 | 2 652 / 2 860 / 2 902 | 2 696 / 2 742 / 2 916 |

Los rangos se separan solo en `synt_n08_d50_s1` y, con las dos opciones, en `ex7_2_3`; en `ex7_2_3` y `ex14_1_7` la
mediana baja 26 % y 15 % con `PR_LIN`. La mejora de `concon` con `FLAT` (0,70 en la corrida única) y el aumento de
`ex14_2_4` están dentro del ruido.

**Instancias fuera de la lista** (`cola3.sh`, `e3/`, `tabla_e3.txt`): las 23 cuyas filas cambian con las opciones y
que no están entre las 215 (largas o excluidas), a 180 s con E, `q2pr`, `q2pr` + `PR_LIN` + `FLAT` y además
`SLOPE=6`. Ninguna configuración resuelve ninguna. La cota inferior al corte, de `q2pr` sin opciones a `q2pr` con
`PR_LIN` + `FLAT`: mejora en `hs101` (784,2 → 852,7; E 841,2), `hs111` (−335,7 → −308,0; E −330,1) y `water-abs`
(210,4 → 214,4; E 210,1); empeora en `hs102` (593,6 → 586,2; E 632,2); en el resto no cambia o se mueve menos de
1 %. Son corridas únicas de 180 s: no es concluyente. `hs111` y las `water` están en la lista de instancias largas
pendiente para la regla de pendiente; conviene agregar ahí estas configuraciones.

## Lectura

1. **El cierre conjunto de productos funciona como se esperaba y es barato**: reproduce la fila de E en el producto
   de dos funciones, nunca engruesa una fila y no se nota en el tiempo. La ganancia en el solver es chica: 5 % de
   celdas en `synt` (de 0,943 a 0,898 frente a E) y `ex7_2_3` en el conjunto del artículo; el resto no cambia.
2. **`schwefel5` no perdía por el producto.** La causa es la función de dominio ancho y `Q2_FLAT` la corrige: con
   las dos opciones ninguna de las 435 instancias queda con la fila más gruesa que la de E.
3. **Pero la fila más angosta de `Q2_FLAT` no mueve el solver** en este conjunto. Hipótesis, sin verificar: actúa cuando el dominio
   de la función es ancho frente a lo que la función varía, y las cajas en que el solver linealiza, después de
   contraer, casi nunca lo son. Las rutas de bisección al azar de `42-grosor-filas` no pasan por la contracción y
   por eso sobrestiman el efecto. Es otra señal, con la de `46-pendiente-funciones`, de que el grosor medido así no
   predice las celdas.
4. **`Q2_PR_SYM` se descarta**: empeora las filas y el solver.

**Añadido el 18 de diciembre:** el barrido de instancias largas a 1800 s está en `50-largas-pendiente-flat`. La
señal a favor de `Q2_FLAT` en `hs101` y `water-abs` no se confirma (en `hs101` queda peor); la de `hs111` sí, y viene
de `Q2_PR_LIN`.

## Por decidir

- Activar `Q2_PR_LIN=1` por omisión en `q2pr`: nunca empeora una fila, costo no medible, ganancia chica.
- Activar `Q2_FLAT=1`: mejora la tabla de grosor frente a E (ninguna instancia más gruesa) sin efecto medible en el
  solver a 300 s; sirve sobre todo para el argumento del artículo si el grosor se sigue reportando. Falta verla en
  las instancias largas (`hs101`, `hs111`, `water`), donde la cota al corte da una señal a favor.
- Quitar `Q2_PR_SYM` del código o dejarla como resultado negativo.

## Archivos

| Archivo | Contenido |
|---|---|
| `test_prlin.cpp`, `test_prlin.txt` | Prueba de validez del cierre conjunto de productos |
| `contencion.sh`, `contencion.txt.gz` | Prueba de contención con las opciones |
| `operadores/`, `tabla_ops.sh`, `tabla_ops.txt` | Funciones sueltas |
| `correr_filas.sh`, `filas_cambios.tsv.gz`, `comparar_filas.py`, `comparar_filas.txt` | Grosor de filas: solo las filas que cambian respecto de `42-grosor-filas/filas.tsv.gz` |
| `cola.sh`, `cfg-opt.txt`, `lista-syn.txt`, `lista-art.txt`, `e1/`, `e2/`, `analisis_cfg.py`, `analisis_e1.txt`, `analisis_e2.txt` | Barridos del solver |
| `cola3.sh`, `cfg-fuera.txt`, `lista-fuera.txt`, `e3/`, `tabla_e3.txt` | Las 23 instancias afectadas que no están en la lista, 180 s |
| `ruido/` | Cinco holguras en las instancias que más cambian |
| `ex7_3_2_holguras.txt` | La terminación sin precisión de `ex7_3_2` |
| `meta.txt` | Binarios, cabecera y variables de cada configuración |
