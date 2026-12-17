# Instancias QCP5 de la biblioteca IQCP-MIQCP, convertidas a Minibex (16 de diciembre de 2026)

La biblioteca de A. Lambert (https://github.com/amelie-lambert/IQCP-MIQCP, licencia EPL 2.0) es la que usan Elloumi,
Lambert, Neveu y Trombettoni (*J. Global Optim.* 91, 2025) para medir QIBEX. La clase IQCP5 minimiza una función
cuadrática de n variables en [0, 20] con 5 restricciones cuadráticas de desigualdad; su versión continua es la
QCP5 del artículo. Allí IbexOpt resuelve las de 10 variables y ninguna de más, con 2 horas de límite.

| Archivo | Qué es |
|---|---|
| `lambert2bch.py` | Conversor del formato `.dat` a `.bch`, en versión continua |
| `bch/` | Las 30 instancias de 10, 20 y 30 variables y `manifiesto.csv` |

Los `.dat` originales están en `~/ibex-local/instancias/qcp-lambert`, no en el repo.

## El formato no está documentado

El repositorio no describe el `.dat`. El conversor usa la lectura que se infiere de los archivos y del artículo, y
la cabecera de `lambert2bch.py` la detalla: objetivo ⟨Q, xxᵀ⟩ + cᵀx con la matriz completa e índices desde 0;
restricciones ⟨D_r, xxᵀ⟩ ≤ e_r con índices desde 1. **Está sin confirmar con las autoras.** Lo que sí está
comprobado es que el `.bch` evalúa lo mismo que esa lectura (con `evalbch` de `../qplib`).

Una señal a favor: con esta lectura las de 10 variables se resuelven en menos de un segundo y las de 20 no en 30 s,
que es lo que el artículo dice de IbexOpt.
