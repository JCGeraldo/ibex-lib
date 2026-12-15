# Símbolo de error antes del cuadrado, y `q2pr` intersectado con `q2sq` (15 de diciembre de 2026)

Dos cambios en los cierres que recuerdan bloques (`q2sq`, `q2pr`); los demás cierres no cambian.

1. **Símbolo antes del cuadrado** (sección 8.4 de `raak/q2/doc/DISENO_RIGOR.md`). El cuadrado de un operando con
   parte cuadrática, (L + q)², guardaba L² en la matriz y acotaba 2Lq + q² aparte, con lo que se perdía que el
   total es ≥ 0 (`32-ex8_4_4bis-intervalos`). Ahora q se reemplaza por r·z_e con un símbolo nuevo antes de elevar
   al cuadrado: (L + r·z_e)² entra completo en la matriz y queda recordado como un solo cuadrado. `Q2_SQ_SYM=0`
   lo apaga.
2. **`q2pr` se intersecta también con `q2sq`** (sección 8.3). Con todos los productos como bloques dados a la
   búsqueda k-nomial no le queda nada, y en `ex8_4_4bis` la fila de `q2pr` salía peor que la de `q2sq`.

| Archivo | Qué es |
|---|---|
| `filas-sin/`, `filas-con/` | Fila del objetivo de `ex8_4_4bis` con `Q2_SQ_SYM=0` y `1` (`diag.cpp` de `32-ex8_4_4bis-intervalos`, que ahora escribe también `q2pr`) |
| `e1/opt.csv` | 221 problemas, 60 s: `q2kn`, y `q2sq` y `q2pr` sin el símbolo (`*_sin`) y con él; P = 8, una sesión, un binario |
| `e2/opt.csv` | `chem`, `chem-1`, `chembis` y `hs088` a 400 s, las mismas cinco variantes |
| `analisis.py`, `analisis.txt` | Comparación; el argumento es el CSV de `35-q2pr/e1` |
| `bearing-holguras.txt` | `bearing` con cinco holguras, con y sin el símbolo |
| `contencion_fb4_fb5.txt` | `test_q2_contencion` con los dos cierres sobre los problemas y los sistemas |
| `cfg-opt.txt`, `lista-*.txt`, `cola.sh`, `cola.log`, `meta.txt` | Configuración (29 min) |

## Resultados

**Rigor.** `test_q2_contencion` con `fb = 4` y `fb = 5`, 30 cajas y 10 puntos: 594 corridas sin fallas, 0 con
fallas; las 18 restantes son los 9 sistemas de 500 a 1000 variables que no terminan en 120 s.

**Sin regresión.** `q2kn` y `q2sq` sin el símbolo dan las mismas celdas que en `35-q2pr` en las 190 instancias.
`q2pr` sin el símbolo difiere solo en `ex8_4_4bis` (9 828 → 9 648), por la intersección con `q2sq`.

**Fila del objetivo de `ex8_4_4bis`.** Hueco inferior en el centro de la caja (f(centro) − cota de la fila):

| Escala | `sh` | `q2sq` sin | `q2sq` con | `q2pr` con |
|---|---:|---:|---:|---:|
| 1 (caja inicial) | 1,72 | 27,9 | 1,20 | 1,20 |
| 0,3 | 0,0538 | 0,544 | 0,0155 | 0,0155 |
| 0,1 | 0,00587 | 0,0206 | 0,00161 | 0,00161 |
| 0,03 | 0,000525 | 0,000649 | 0,000142 | 0,000142 |
| 0,01 | 5,82e-05 | 3,44e-05 | 1,56e-05 | 1,56e-05 |
| 0,003 | 5,24e-06 | 1,91e-06 | 1,40e-06 | 1,40e-06 |

**Los 221 problemas (60 s).** El símbolo cambia las celdas en una sola de las instancias que resuelven las dos
variantes: `ex8_4_4bis`, de 9 648 a 9 586. Tiempo por celda: 1,007 (`q2sq`) y 0,994 (`q2pr`).

| | `q2kn` | `q2sq` sin | `q2sq` con | `q2pr` sin | `q2pr` con |
|---|---:|---:|---:|---:|---:|
| Resueltas en 60 s | 190 | 190 | 189 | 191 | 190 |

La que deja de resolverse en 60 s es `bearing` (9 706 celdas en 26 s sin el símbolo; más de 25 882 con él). Es
ruido: con cinco holguras de 0 a 10⁻¹¹ y 300 s, sin el símbolo usa entre 9 706 y 48 112 celdas (media geométrica
22 400) y con él entre 13 706 y 46 092 (23 400). Las 9 706 eran el extremo favorable de su rango.

**Instancias largas (400 s).** Celdas y tiempo:

| | `q2kn` | `q2sq` sin | `q2sq` con | `q2pr` sin | `q2pr` con |
|---|---:|---:|---:|---:|---:|
| `chem` | 112 666 · 129 s | 112 666 · 130 s | 112 666 · 131 s | 64 828 · 82 s | 64 828 · 82 s |
| `chembis` | 58 334 · 62 s | 58 334 · 62 s | 58 334 · 61 s | 39 414 · 43 s | 39 414 · 43 s |
| `hs088` | 366 · 71 s | 384 · 131 s | 346 · 133 s | 384 · 147 s | 346 · 150 s |

## Lectura

- El cambio hace lo que debía en la cota: la pérdida en cajas grandes desaparece (27,9 → 1,2 en la caja inicial)
  y la fila del objetivo queda entre 1,4 y 3,7 veces más ajustada que la de `sh` en todas las escalas.
- En celdas casi no se nota: `ex8_4_4bis` baja 0,6 % y `hs088` de 384 a 346. En este conjunto hay muy pocos
  cuadrados de operandos con parte cuadrática, y donde los hay la búsqueda no depende de esa cota.
- No tiene costo medible (tiempo por celda 1,00).
- `q2pr` ya no puede dar una fila peor que `q2sq`; en `hs088` paga las tres pasadas del cierre (2,1 veces `q2kn`).
