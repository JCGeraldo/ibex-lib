# QCP5 de la biblioteca de A. Lambert (17 de diciembre de 2026, exploratorio)

Veinte instancias QCP5 (10 de 10 variables y 10 de 20), el banco que usa el artículo de QIBEX (Elloumi, Lambert,
Neveu y Trombettoni, 2025), convertidas con `raak/instancias/qcp-lambert/lambert2bch.py`. **El formato de origen
no está documentado y la lectura del conversor está sin confirmar con las autoras.** Cinco configuraciones, 300 s,
P = 8, binario de las fuentes de `e4280b04`:

| Etiqueta | Relajación |
|---|---|
| `xn` | IbexOpt por omisión (XTaylor) |
| `art_exact`, `art_q2kn` | Solo la fila afín: E o `q2kn` |
| `compo_exact`, `compo_q2kn` | XTaylor más la fila afín |

| Archivo | Qué es |
|---|---|
| `e3/opt.csv` | Las 100 corridas |
| `analisis.py`, `analisis.txt` | Resumen (`python3 analisis.py e3/opt.csv xn --detalle`) |
| `cfg-qcp.txt`, `lista-qcp.txt`, `barrido_lr.py`, `cola3.sh` | Configuración y cola |

Corrió de 03:54 a 04:29 con hasta tres procesos más de prioridad baja en la máquina (pruebas de ruido y de
pendiente): los tiempos de las instancias de 10 variables, de pocos segundos, son solo indicativos.

## Resultados

Las de 10 variables las resuelven las cinco; las de 20, ninguna en 300 s, como reporta el artículo para IbexOpt.

**Las 10 de 10 variables** (celdas / tiempo frente a `xn`, media geométrica):

| | `art_exact` | `art_q2kn` | `compo_exact` | `compo_q2kn` |
|---|---:|---:|---:|---:|
| Celdas / tiempo | 1,091 / 0,806 | 1,038 / 0,747 | 0,662 / 0,902 | 0,663 / 0,848 |

**Las 10 de 20 variables:** la mejor cota inferior al corte la tiene `art_q2kn` en las diez. Por ejemplo, en
`IQCP5_20_20_01` (mejor valor encontrado −22 228): `xn` −56 545, `art_exact` −50 982, `compo_exact` −54 134,
`art_q2kn` −46 672, `compo_q2kn` −52 558. La brecha sigue siendo enorme con todas.

## Lectura

- En este banco, cuadrático denso, la fila de `q2kn` no cambia el alcance: nadie pasa de 10 variables.
- La fila afín sola usa las mismas celdas que XTaylor y es 20 a 25 % más rápida; las dos juntas bajan las celdas
  a dos tercios.
- `q2kn` y E dan casi lo mismo en las de 10 variables; en las de 20, `q2kn` lleva la mejor cota, pero lejos del
  óptimo. Aquí es donde QIBEX gana con una relajación convexa de la cuadrática completa (en su artículo, 212
  de 235 instancias contra 66 de IbexOpt), que es otra clase de método.
- Antes de usar estas cifras en el artículo hay que confirmar el formato.
