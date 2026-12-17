# Instancias de QPLIB convertidas a Minibex (16 de diciembre de 2026)

QPLIB (Furini y otros, *Math. Prog. Comp.* 11, 2019; https://qplib.zib.de, licencia CC-BY 4.0) es la biblioteca de
referencia de problemas cuadráticos. Aquí están el conversor del formato `.qplib` a `.bch` y las instancias
continuas de hasta 60 variables.

| Archivo | Qué es |
|---|---|
| `qplib2bch.py` | Conversor: una instancia, una carpeta (`--dir`), comprobación contra las soluciones publicadas (`--verificar`) y puntos de prueba (`--puntos`) |
| `evalbch.cpp` | Evalúa un `.bch` con IBEX en los puntos de `--puntos` y compara con los valores calculados desde el `.qplib` |
| `bch/` | Las 31 instancias convertidas y `manifiesto.csv` (las 64 que se intentaron y por qué se descartó cada una) |

Los `.qplib` originales, `qplib.solu` y las soluciones no están en el repo; quedaron en `~/ibex-local/instancias/qplib`.

```
python3 qplib2bch.py --dir DIR_QPLIB bch --nmax 60 --no-acotadas
python3 qplib2bch.py --verificar DIR_QPLIB        # necesita qplib.solu y sol/NOMBRE.sol
```

## Convención de los términos cruzados

El objetivo es ½xᵀQ⁰x + b⁰ᵀx + q⁰ y cada restricción cl ≤ ½xᵀQⁱx + bⁱᵀx ≤ cu. En el archivo, **cada entrada listada
(i, j, v) aporta ½·v·xᵢxⱼ, también fuera de la diagonal**. Simetrizarla (contar v·xᵢxⱼ) duplica los cruces.

Comprobado con las soluciones publicadas en el sitio: con esta lectura las 31 instancias reproducen su mejor valor
conocido (diferencia relativa de 10⁻¹⁰ o menos) con el punto factible; con la lectura simétrica, ninguna. El lector
de septiembre (`qplib_reader.py`, usado en `results/03-qplib`) y el de `medir_q.py` usan la simétrica.

## Qué se convierte y qué no

- Solo variables continuas. Las binarias se descartan, salvo con `--relajar-binarias`, que las deja continuas en
  [0, 1]: es otro problema.
- `maximize` se escribe como minimizar el objetivo cambiado de signo.
- cl ≤ g ≤ cu se escribe como una igualdad si cl = cu, y si no como una o dos desigualdades.
- Las cajas no acotadas se descartan, salvo con `--no-acotadas` (cotas `-oo`, `+oo`). Dos de las 31 son así:
  `QPLIB_0018` y `QPLIB_2967`.

## Las 31 instancias

De las 134 continuas de QPLIB, 31 tienen 60 variables o menos: una de 17, tres de 25 y el resto de 30 a 60. Casi
todas son densas (hasta 1 830 términos por función y hasta 686 restricciones), y solo leer el archivo con IBEX toma
desde segundos hasta minutos. Según Elloumi y otros (2025), IbexOpt no resuelve en 2 horas las de este tipo con más
de 28 variables. Sirven para comparar cotas al corte, no número de instancias resueltas.
