# 25 · Búsqueda de instancias reales con material para el k-nomial

16 y 20 de noviembre de 2026. Pregunta: ¿hay, en las bibliotecas públicas, modelos con productos de dos
formas afines que compartan varias variables de la misma clase de signo, fuera de los que ya conocíamos?

## Método

`analysis/escaneo_gams.py` recorre los árboles de expresión de modelos GAMS escalares. Para cada producto de
dos formas afines `a(x)·b(x)` cuenta las variables compartidas por clase de signo (`a_v b_v > 0` y
`a_v b_v < 0`); hay material cuando una clase tiene al menos dos variables. Distingue:

- **genuino**: los dos factores son formas distintas;
- **cuadrado**: los dos factores son la misma forma (`(a)*(a)`), es decir, un cuadrado escrito como producto;
- **fun**: forma afín por `f(forma afín)` (por ejemplo `log`), con las mismas clases respecto del argumento;
- **levantado**: `z1*z2` con `z1`, `z2` definidas cada una por una igualdad lineal; el material solo aparece
  si se eliminan esas variables;
- **cadenas**: productos de tres o más formas afines con al menos dos variables comunes.

Es un escaneo sintáctico: no ve los productos en que un factor no lineal se vuelve forma afín durante la
evaluación. Para eso sirve el filtro dinámico de `11-filtro-instancias` y `14-filtro-resto`.

Fuentes: `minlplib_gms.zip` de minlplib.org (versión del 2025-08-07) y las versiones GAMS de las tres
bibliotecas COCONUT (arnold-neumaier.at/glopt/coconut/Benchmark). Los modelos no están en el repositorio.

## Resultado

| Biblioteca | Modelos escaneados | Con material | Genuino | Solo cuadrados | fun | Levantado |
|---|---|---|---|---|---|---|
| MINLPLib | 1569 de 1633 | 32 | 3 | 29 | 10 | 3 |
| COCONUT 1 (GLOBALLib) | 241 | 0 | 0 | 0 | 10 | 4 |
| COCONUT 2 (CUTE) | 545 | 12 | 0 | 12 | 0 | 0 |
| COCONUT 3 (CSP) | 332 | 0 | 0 | 0 | 0 | 2 |

Quedaron fuera 64 modelos de MINLPLib de más de 3 MB. En COCONUT 1 hay 11 modelos con ecuaciones que el
escáner no pudo leer (no están en formato escalar); esa biblioteca está contenida en MINLPLib. Tablas por
instancia en `escaneo/`.

- **Genuino (3):** `st_e25` (programa multiplicativo lineal de Thoai 1991, 4 variables, una clase de 4);
  `johnall` (gestión de activos: 380 cadenas de 12 factores sobre las mismas 3 variables; 4 continuas y 190
  binarias) y `saa_2` (misma aplicación: 2000 cadenas de 12 factores sobre 5 variables; 4407 variables, 400
  binarias).
- **Solo cuadrados (41):** entre ellos `3pk` y `mistake`, que están en nuestro conjunto de benchmarks
  (`instancias/reales/3pk-borne.bch` y `benchs/UBinvar/mistake.bch` tienen los cuadrados escritos como
  `(a)*(a)`), además de `grouping`, `tointqor`, `spectra2` y las familias `kall_*` y `obstcl*`.
- **fun (10):** las `ex6_2_*`, ya conocidas.
- **Levantado:** `ex9_2_*` (binivel), `combustion`, `comb3000`, con clases de 2 variables.

## Instancias convertidas

`analysis/gams2minibex.py` convierte un modelo GAMS escalar a Minibex. En `instancias/`:

| Archivo | Qué es | Corrida con `ibexopt-raak` (k=0 y k=6) |
|---|---|---|
| `st_e25.bch` | `st_e25`; las cotas superiores se agregaron a partir de la primera restricción y `x >= 0` | 2 celdas en ambos casos; óptimo 0.890193 (MINLPLib: 0.89019359). Bloques en 6 de 6 productos; radio cuadrático frente a fAF2 1.000 → 0.759 |
| `johnall_obj.bch` | objetivo de `johnall` con la restricción de presupuesto; sin las 190 restricciones por escenario ni sus binarias (es otro problema) | 2 celdas en ambos casos; óptimo −224.7302, igual al mejor valor conocido del modelo original. Bloques en 12 540 de 12 540 productos; radio 0.892 → 0.715 |

La relajación continua de `johnall` (binarias en [0, 1], 194 variables) no devolvió nada en 200 s con un
límite de 60 s; no se investigó. `saa_2` no se convirtió.

## `johnall` en detalle

Origen: MINLPLib, instancia `johnall` (añadida el 2001-05-01; fuente «GAMS Client», área «Asset Management»).
La página no trae descripción ni referencia; lo que sigue se dedujo de las ecuaciones del modelo.

- Variables continuas `x1`, `x2`, `x3`, `x4` en [0, 1], con `x1 + x2 + x3 + x4 = 1` (ecuación `e2`): reparto de
  una cartera entre tres activos y un resto. `x4` solo aparece en esa ecuación.
- Cada factor tiene la forma `1 + r1*x1 + r2*x2 + r3*x3`: el retorno de la cartera en un periodo. El producto
  de 12 factores es la riqueza acumulada tras 12 periodos en un escenario.
- Objetivo (`e1`): minimizar el negativo de la suma de 190 de esos productos (un producto por escenario).
- Restricciones `e3` a `e192`: una por escenario, `producto - c_s * b_s >= 0` con `b_s` binaria y `c_s` entre
  1,03 y 1,06 aproximadamente.
- Restricción `e193`: `(1/190) * suma de b_s >= 0.1`, es decir, al menos el 10 % de los escenarios debe
  superar su umbral.
- En total 4 variables continuas, 190 binarias, 380 cadenas de 12 factores (190 en el objetivo y 190 en las
  restricciones) y 12 540 productos de dos formas afines cuando la aritmética afín multiplica factor a factor.
- Mejor valor conocido del modelo original (MINLPLib): −224.7301616.

Conversión (desde `~/ibex-local`, con el modelo en `instancias/externas/minlplib/minlplib/gms/`):

```
python -I analysis/gams2minibex.py johnall.gms johnall_obj.bch --relax --solo-objetivo e2
python -I analysis/gams2minibex.py johnall.gms johnall_rel.bch --relax
python -I analysis/gams2minibex.py st_e25.gms st_e25.bch --cota x1=7.294,x2=56.05,x3=3.768,x4=16.91
```

En `st_e25.bch` el objetivo se reescribió a mano como `(A)*(B)`; el conversor deja `-(-(A)*(B))`.

Corridas del 2026-11-20, una por variante, mientras corría la etapa 8 de `24-final-0015` (los tiempos no son
comparables con nada): `ibexopt-raak --lr=art --arith=raa --knomial_k=<0|6> --trig=auto -t 45 <archivo>`.
No se probaron AF2 ni k = 2, 3, 4.

Pendiente:

- `johnall_rel.bch` (binarias relajadas a [0, 1]; 194 variables, 192 restricciones) no está en el repositorio;
  queda en `~/ibex-local/instancias/multiplicativos/`. Con `-t 60` no imprimió nada y se cortó a los 200 s en
  las dos variantes: el solver no llega a revisar el límite de tiempo. No se sabe en qué fase se queda.
- La coincidencia del óptimo de `johnall_obj` con el del modelo original se observó a la precisión del solver
  (intervalo [−224.730387, −224.730162]); no se verificó que el punto encontrado cumpla las restricciones por
  escenario con alguna asignación de binarias.
- `saa_2` (5 activos, 2000 escenarios) no se convirtió.

## Lectura

La estructura que aprovecha el k-nomial casi no aparece en estas bibliotecas, y donde aparece con datos
reales los problemas se resuelven en el nodo raíz: la reescritura actúa, pero no hay árbol que reducir. La
clase de `synq` (suma de productos de formas afines con restricciones lineales) corresponde a los programas
multiplicativos lineales generalizados (Konno y Kuno 1992; Ryoo y Sahinidis 2003), cuyos bancos de prueba
son ejemplos pequeños e instancias aleatorias.
