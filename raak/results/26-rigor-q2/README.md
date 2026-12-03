# 26 · Versión rigurosa de las formas de grado 2 frente a la sin modificar

2 de diciembre de 2026, de 02:15 a 06:26, una sola sesión, 8 procesos. Compara la versión rigurosa en punto
flotante de `q2` y `q2kn` (`raak/q2`, commit `fda6297c`, diseño en `raak/q2/doc/DISENO_RIGOR.md`) con el
código de origen (`rilianx/raa-affine-arithmetic` `13898ab2`, margen de 10⁻¹³), y las dos con `af2` y `sh`.

## Qué se corrió

| Etapa | Carpeta | Contenido |
|---|---|---|
| 1 | `e1/` | 221 problemas de optimización a 30 s y 17 sistemas a 120 s |
| 2 | `e2/` | Los 221 problemas a 30 s con las semillas 1, 2, 3 y 7, solo las cuatro configuraciones `q2` |
| 3 | `e3/` | Los 221 problemas a 300 s y los 17 sistemas a 900 s |

- **Instancias de optimización:** las 173 del barrido del repositorio de origen (38 de Ibex, `3pk-borne`,
  `mistake`, `s365mod`, 78 `synq`, 54 `fqf`) más 24 `synl` y 24 `synt`. Sistemas: los 17 de `20-benchs-solver`.
- **Configuraciones** (`cfg-opt.txt`, `cfg-csp.txt`): `af2`, `sh`, `q2_ref`, `q2kn_ref` con el binario de origen
  y `q2_rig`, `q2kn_rig` con el riguroso. Optimización con `--lr=art`; sistemas con `--ctc=default-xn+affine`.
- Las configuraciones de una misma instancia corren seguidas (`raak/q2/scripts/barrido_cfg.py`), así que sus
  tiempos son comparables. `cola.sh` es la cola, `cola.log` su avance, `meta.txt` los binarios.
- `analisis.py` genera `analisis.txt`.

## Rigurosa frente a sin modificar

**Resultados iguales.**
- Ninguna inconsistencia de óptimos entre las seis configuraciones, a 30 s y a 300 s.
- Sistemas: mismo estado en los 17, a 120 s y a 900 s, y el mismo número de soluciones en todos los que
  terminan.
- Resueltas de 221 a 30 s: `q2` 182 y 184 (sin modificar y rigurosa), `q2kn` 185 y 187. A 300 s: `q2` 199 y
  198, `q2kn` 202 y 202.

**Celdas iguales en promedio.** Cociente rigurosa / sin modificar, media geométrica sobre las resueltas por
ambas:

| | `q2` | `q2kn` |
|---|---|---|
| 30 s, semilla 42 | 1,012 (182) | 1,021 (185) |
| 300 s, semilla 42 | 0,973 (198) | 0,986 (202) |
| 30 s, cinco semillas | 1,009 (913 pares) | 1,015 (923 pares) |
| Lo mismo sin las instancias bimodales | 1,002 (175) | 1,007 (175) |
| Sistemas, 900 s | 0,996 (16) | 0,994 (16) |

- De los 913 pares instancia-semilla de `q2`, 448 tienen las mismas celdas, 241 más y 224 menos. Con `q2kn`:
  465, 255 y 203.
- En `fqf` (formas cuadráticas, sin funciones) coinciden 162 de 165 pares con `q2` y 170 de 171 con `q2kn`.
- «Bimodales» son las 7 u 8 instancias cuyo número de celdas cambia más de 3 veces entre semillas en una misma
  versión (`alkyl`, `launch`, tres `synt`, dos `synl`): cierran en decenas de celdas o en miles según cuándo
  aparece un buen punto factible.

**Las diferencias grandes son ruido.** `alkylbis` pasa de 31 992 celdas a 90 y `bearing` de 34 290 a 9 706 con
la versión rigurosa; `alkyl` con la semilla 7 pasa de 86 a 8 400. Dos comprobaciones:

1. La holgura total de la fila (ancho del resto más dos veces el término de redondeo) nunca es mayor en la
   versión rigurosa: cociente máximo 1 en `launch`, `himmel16`, `synl_n10_d90_s1`, `ex5_2_2_case3`, `alkyl` y
   `ex14_2_3`, con 420 cajas por instancia en siete escalas (`diag/`). En las restricciones lineales es unas
   mil veces menor, porque ahí la holgura era solo el margen.
2. Agregando a la versión rigurosa una holgura relativa artificial, las celdas no siguen ninguna tendencia:

   | instancia (semilla 42) | sin modificar | rigurosa | +10⁻¹³ | +10⁻¹¹ | +10⁻⁹ |
   |---|---|---|---|---|---|
   | `launch` | 126 | 134 | 108 | 466 | 212 |
   | `himmel16` | 4 788 | 4 528 | 4 854 | 4 368 | 5 252 |
   | `ex5_2_2_case3` | 22 | 56 | 62 | 22 | 22 |

   Estas búsquedas son sensibles a perturbaciones de 10⁻¹³ en las filas, en cualquier dirección.

**Costo.** Tiempo por celda, rigurosa / sin modificar, en las instancias de al menos 1 s a 300 s:

| | todas | `fqf` | Ibex | `synl` | `synq` | `synt` | sistemas |
|---|---|---|---|---|---|---|---|
| `q2` | 1,06 (69) | 1,02 | 1,04 | 1,09 | 1,09 | 1,09 | 1,02 |
| `q2kn` | 1,06 (61) | 1,02 | 1,04 | 1,06 | 1,11 | 1,11 | 1,01 |

## Frente a `af2` y `sh` (versión rigurosa, 300 s)

Resueltas de 221: `af2` 159, `sh` 178, `q2` 198, `q2kn` 202. Celdas / tiempo, media geométrica sobre las
resueltas por las dos configuraciones de cada cociente:

| familia | `sh` / `af2` | `q2` / `af2` | `q2kn` / `af2` | `q2kn` / `sh` | `q2kn` / `q2` |
|---|---|---|---|---|---|
| todas | 0,573 / 0,607 | 0,307 / 0,314 | 0,256 / 0,281 | 0,309 / 0,323 | 0,762 / 0,833 |
| Ibex | 0,842 / 0,881 | 0,662 / 0,645 | 0,625 / 0,658 | 0,742 / 0,747 | 0,944 / 1,020 |
| `synq` | 0,266 / 0,294 | 0,054 / 0,060 | 0,038 / 0,050 | 0,066 / 0,078 | 0,621 / 0,735 |
| `fqf` | 1,001 / 0,976 | 0,796 / 0,738 | 0,606 / 0,531 | 0,606 / 0,544 | 0,716 / 0,686 |
| `synl` | 0,580 / 0,633 | 0,435 / 0,475 | 0,414 / 0,463 | 0,670 / 0,692 | 0,951 / 0,976 |
| `synt` | 0,632 / 0,694 | 0,557 / 0,554 | 0,555 / 0,624 | 0,866 / 0,878 | 0,986 / 1,113 |

`synl` y `synt` no estaban en el barrido de origen. En ellas el k-nomial casi no agrega sobre el cierre término
a término.

## Notas

- **Reproducción del origen.** El binario sin modificar da las mismas celdas que su CSV publicado
  (`raak/q2/referencia/opt_q2_soplex_t30.csv`) en las 492 corridas que resuelven ambos. Con 8 procesos nuestra
  máquina tarda 1,44 veces lo suyo, así que a 30 s resuelve 3 o 4 instancias menos por configuración.
- **Cocientes de `synq`.** De ese CSV salen 0,304 (`sh`), 0,067 (`q2`) y 0,048 (`q2kn`) frente a `af2`, igual
  que aquí a 30 s. El documento del cambio de foco cita 0,206, 0,028 y 0,019; no se pudo determinar de qué
  corrida vienen.
- `like` y `like-1` dan `ERROR` en las seis configuraciones, igual que en el CSV de origen.
- En `Trigexp2-3` a 900 s las dos versiones terminan sin validar todo, con 0 soluciones y un número distinto
  de cajas sin decidir (580 584 y 580 065).
- Las semillas 1, 2, 3 y 7 dan resultados idénticos entre sí en varias instancias (por ejemplo `himmel16`): la
  semilla solo influye donde la búsqueda usa el generador aleatorio. Para medir ruido conviene además perturbar
  la holgura, como en la tabla de arriba.
- `q2pc` y `q2full` no se corrieron: su cierre aún no es riguroso.
