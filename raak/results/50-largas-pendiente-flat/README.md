# Instancias largas con la regla de pendiente, `Q2_FLAT` y `Q2_PR_LIN` (18 de diciembre de 2026)

Lo que faltaba de `46-pendiente-funciones` y de `49-productos-funciones`: las opciones experimentales en las
instancias que no se resuelven en 300 s. Catorce instancias del conjunto del artículo (las 12 cuyas filas cambian con
la regla de pendiente, más `hs101` y `hs102`), 1800 s, `--lr=art`, 8 procesos, de noche (02:01 a 08:15; E como
referencia de 08:15 a 09:15). Binario congelado de `49-productos-funciones`. Corridas únicas, sin protocolo de ruido.

Configuraciones: `q2kn` y `q2pr` sin opciones; `_s6` = `Q2_SLOPE=6`; `q2kn_flat` = `Q2_FLAT=1`; `q2pr_linflat` =
`Q2_PR_LIN=1 Q2_FLAT=1`; `q2pr_todo` = las tres.

## Resultado

Solo `hs102` se resuelve con todas. `dnieper` queda al borde del límite: `q2kn` la resuelve en 1 797 s y las demás
se cortan con la brecha casi cerrada (0,02 en 18 744); no es señal. En el resto se compara la cota inferior al corte.
`tabla.txt` da el cambio de esa cota respecto del cierre sin opciones, en % de la brecha (mejor cota superior
conocida menos la cota inferior sin opciones):

| Instancia | `q2kn` + `SLOPE=6` | `q2kn` + `FLAT` | `q2pr` + `SLOPE=6` | `q2pr` + `PR_LIN` + `FLAT` | las tres |
|---|---:|---:|---:|---:|---:|
| `chakra-1` | −0,6 | 0,0 | −0,6 | 0,0 | −0,6 |
| `ex8_4_8` | +0,1 | 0,0 | 0,0 | −0,2 | −0,2 |
| `hs090` | −3,3 | +3,3 | −5,9 | +2,0 | −1,7 |
| `hs101` | −2,4 | −15,0 | −2,8 | −30,2 | −40,6 |
| `hs102` (celdas, resuelta) | 1,000 | 0,997 | 1,000 | 0,961 | 0,961 |
| `hs107` | 0 | 0 | 0 | 0 | 0 |
| `hs111` | 0,0 | −0,1 | 0,0 | +7,8 | +7,8 |
| `water-abs` | +0,7 | +0,1 | +0,3 | 0,0 | −0,5 |
| `water1-abs` | +0,2 | −0,3 | +0,1 | −0,4 | −0,5 |

En `chakra`, `chenery-1`, `water` y `water1` ninguna configuración encuentra un punto factible; la cota inferior
cambia 0,1 % de su valor o menos (con `SLOPE=6` baja en `chakra` y `chenery-1` y sube en las dos `water`).

- **Regla de pendiente (`Q2_SLOPE=6`):** no mejora ninguna cota en más de 1 % de la brecha; la empeora en `hs090` y
  `hs101` (2 a 6 %). En `hs102` las celdas son idénticas. En las largas no aporta.
- **`Q2_FLAT`:** sola (con `q2kn`) no cambia nada salvo `hs101`, donde la cota queda peor (15 % de una brecha de
  2,2), y `hs090`, donde queda mejor (3 %). La señal a favor que se vio a 180 s en `hs101` y `water-abs` no se
  confirma.
- **`Q2_PR_LIN`:** la mejora de `hs111` (cota de −329,9 a −308,0; E −329,8) aparece con `q2pr` + `PR_LIN` + `FLAT` y
  no con `q2kn` + `FLAT`, así que viene del cierre de productos. Es la misma cota que a 180 s: se estanca en ese
  nivel. En `hs102` da 3,9 % menos de celdas con el mismo tiempo.
- **`hs101` con `FLAT`** empeora con los dos cierres, pero la brecha es chica y es una corrida única: no se puede
  separar del ruido de la búsqueda sin repetir con holguras.
- **Costo por celda:** en `hs102`, `q2pr` usa las mismas celdas que `q2kn` y 22 % más de tiempo (1 012 s contra
  827 s). En `hs090` las formas de grado 2 procesan entre 800 y 2 700 celdas en 1800 s contra 18 900 de E: la
  expresión es muy grande y el cierre es caro; ahí E queda con mejor cota.

## Lectura

Las instancias largas no dan motivo para activar la regla de pendiente ni `Q2_FLAT`: ninguna cambia lo que se
resuelve y las cotas se mueven poco y en los dos sentidos. Lo único con señal a favor es `Q2_PR_LIN` (`hs111`,
`hs102`), que se suma a `ex7_2_3` y `synt` de la carpeta 49. La decisión sobre `Q2_SLOPE=6` queda apoyada solo en el
conjunto de 300 s (1 % menos de celdas, 2 % menos de tiempo, tres pérdidas estables frente a E corregidas).

## Archivos

| Archivo | Contenido |
|---|---|
| `cola.sh`, `cfg-opt.txt`, `cfg-exact.txt`, `lista.txt`, `cola.log`, `meta.txt` | Cómo se corrió |
| `e1/opt.csv`, `e2/opt.csv` | Corridas (opciones; E) |
| `tabla.py`, `tabla.txt` | Estado, celdas y cotas por instancia, y cambio de la cota en % de la brecha |
