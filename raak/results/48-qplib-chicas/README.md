# Seis instancias chicas de QPLIB (17 de diciembre de 2026, exploratorio)

Las seis instancias continuas más chicas de las 31 convertidas en `raak/instancias/qplib` (`QPLIB_1507`, `1922`,
`2416`, `2590`, `2894`, `3318`), con las cinco configuraciones de `45-qcp5`, a 300 s y P = 8.

| Archivo | Qué es |
|---|---|
| `e5/opt.csv` | Las 30 corridas |
| `analisis.py`, `analisis.txt` | Resumen (`python3 analisis.py e5/opt.csv xn --detalle`) |
| `cfg-qcp.txt`, `lista-qplib.txt` | Configuración |

## Resultados

Ninguna configuración resuelve ninguna. En 300 s se procesan entre 90 y 5 000 celdas: son problemas densos y cada
celda cuesta décimas de segundo o más.

| Instancia | Celdas `xn` | Celdas `art_q2kn` | Cota inferior `xn` | Cota inferior `art_exact` | Cota inferior `art_q2kn` | Mejor valor encontrado |
|---|---:|---:|---:|---:|---:|---:|
| `QPLIB_1507` | 236 | 922 | −21,16 | −18,08 | −14,97 | −3,02 |
| `QPLIB_1922` | 90 | 784 | −70,13 | −63,83 | −63,83 | −27,70 |
| `QPLIB_2416` | 552 | 1 338 | 4,40 | 5,00 | 5,00 | ninguno |
| `QPLIB_2590` | 662 | 1 720 | 4,40 | 5,00 | 5,00 | ninguno |
| `QPLIB_2894` | 2 258 | 5 270 | 3,826 | 3,841 | 3,841 | ninguno |
| `QPLIB_3318` | 982 | 2 824 | 4,40 | 5,00 | 5,00 | ninguno |

## Lectura

- QPLIB queda fuera del alcance de IbexOpt con cualquiera de estas relajaciones, en este límite de tiempo.
- La fila afín sola procesa 2 a 9 veces más celdas que XTaylor en el mismo tiempo y deja una cota algo mejor; entre E
  y `q2kn` solo hay diferencia en `QPLIB_1507`.
- No sirve como banco para el artículo salvo como límite declarado.
