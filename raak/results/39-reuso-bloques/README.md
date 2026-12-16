# Reutilizar en las subcajas los bloques k-nomiales de la raíz (16 de diciembre de 2026)

Prueba preliminar para la idea de resolver una SDP en la caja raíz y reutilizar su certificado en las subcajas. La
pregunta que se puede contestar con lo que hay: si un certificado calculado en la raíz sigue sirviendo más abajo.
Aquí el certificado son los bloques del cierre k-nomial. En una restricción puramente cuadrática la matriz en las
variables no cambia con la caja, así que los bloques de la raíz, reescalados por los radios (u_i r_i / r0_i), son
una descomposición válida en cualquier subcaja; la cota (`knomial_blocks_bound`) es rigurosa para bloques
cualesquiera. Se usan `synq` y `fqf`, que son puramente cuadráticas.

| Archivo | Qué es |
|---|---|
| `reuso.cpp`, `filas.tsv`, `lista.txt` | Fuera del solver: 282 funciones cuadráticas de las 132 instancias, 28 200 subcajas |
| `analisis.py`, `analisis.txt` | Tablas de la parte fuera del solver |
| `solver/e1/opt.csv` | Dentro del solver: `q2kn` sin (`kn`) y con (`knr`) reuso, cinco holguras cada uno, 60 s, P = 8 |
| `solver/reuso.patch` | Cambio de diagnóstico sobre `ibex_LinearizerQuad2.h` (`Q2_KN_REUSE=1`); no está en `raak/q2/src` |
| `analisis_solver.py`, `analisis_solver.txt` | Tablas de la parte dentro del solver |

El binario del solver es el del commit `e4280b04` con `solver/reuso.patch` y `../36-ruido-q2pr/holgura.patch`.

## Fuera del solver

Subcajas: caminos de 2 a 40 bisecciones desde la raíz, al azar o concentradas en un tercio de las variables (para
forzar cajas alargadas), 10 caminos por profundidad y función. En cada una, ancho del resto con los bloques de la
raíz dividido por el ancho con bloques buscados en la subcaja (los dos intersectados con el término a término):

| Bisecciones | `synq`, al azar | `synq`, concentradas | `fqf`, al azar | `fqf`, concentradas |
|---|---:|---:|---:|---:|
| 2 | 1,003 | 1,003 | 1,001 | 1,001 |
| 5 | 1,005 | 1,008 | 1,005 | 1,005 |
| 10 | 1,011 | 1,014 | 1,006 | 1,010 |
| 20 | 1,014 | 1,021 | 1,012 | 1,014 |
| 40 | 1,019 | 1,024 | 1,018 | 1,020 |

- La mediana es 1,000 en todos los casos. A 40 bisecciones el reuso es más de 10 % peor en 5 a 9 % de las subcajas.
- El reuso conserva el 90 % (`synq`) y el 95 % (`fqf`) de lo que el k-nomial le gana al término a término. Ese
  margen es chico de por sí: el término a término es 1,10 y 1,16 veces más ancho que el k-nomial.
- Buscar además sobre lo que dejan los bloques de la raíz da lo mismo que el reuso solo.
- Tiempo por evaluación: evaluar la forma cuesta 27 µs (`synq`) y 112 µs (`fqf`); el cierre buscando, 5,0 y 33 µs;
  reutilizando, 2,1 y 14 µs. El reuso ahorra de 5 % (3 variables) a 13 % (20 variables) de evaluar más cerrar.

## Dentro del solver

`q2kn` con y sin reuso, 132 instancias, 60 s, cinco holguras de 0 a 10⁻¹¹ por variante para promediar el ruido
(`36-ruido-q2pr`). Los bloques se guardan en la primera caja en que se linealiza cada restricción.

| | Instancias | Celdas, reuso / nuevo | Sube siempre | Baja siempre | Se mezclan |
|---|---:|---:|---:|---:|---:|
| Todas las resueltas en las 10 corridas | 112 | 1,020 | 21 | 7 | 84 |
| `synq` | 78 | 1,021 | 13 | 3 | 62 |
| `fqf` | 34 | 1,019 | 8 | 4 | 22 |
| Las que tardan 10 s o más | 8 | 0,989 | 2 | 3 | 3 |

- Resueltas: 112 a 114 de 132 según la holgura, con y sin reuso.
- Tiempo total: 1,012. Tiempo por celda: 0,89 en `synq`, 1,24 en `fqf`, 0,97 en conjunto. El de `fqf` no es del
  cierre: en `fqf_n20_d010_mixta_s2` la linealización tarda lo mismo (0,04 s) y el total pasa de 1,0 a 5,3 s, es
  decir, el LP se vuelve más lento con las filas del reuso. La corrida fue de tarde, con la máquina en uso, y los
  tiempos de una misma variante varían hasta 2 veces entre holguras.
- Evaluar y cerrar las formas es entre 7 y 39 % del tiempo del solver en las instancias de 1 s o más que se
  miraron (33 a 39 % en `synq`, 7 a 25 % en `fqf`).

## Lectura

- Un certificado calculado en la raíz sigue sirviendo en las subcajas: el resto queda 1 % más ancho en promedio y
  2 % a 40 bisecciones, y en el solver cuesta 2 % más de celdas. Para la SDP es buena señal: no parece necesario
  volver a resolverla en cada nodo.
- El reuso no ahorra tiempo de forma apreciable, porque la búsqueda de bloques es una parte chica del nodo. La
  ventaja de una SDP en la raíz tendría que venir de una cota mejor, no de un cierre más barato.
- Falta lo que esta prueba no puede decir: cuánto mejor es el certificado de la SDP que el k-nomial en las
  subcajas, y si eso baja las celdas. El margen frente al término a término ya es chico (10 a 16 % de ancho).
- Vale para restricciones puramente cuadráticas. Con funciones o productos de tres factores la matriz depende de
  la caja y el certificado de la raíz hay que corregirlo o recalcularlo.
