#!/usr/bin/env bash
# Corre filas sobre lista.txt (un proceso, 120 s por instancia). uso: bash correr.sh RUTA/filas
cd "$(dirname "$0")"; : > filas.tsv; : > fallas.txt   # despues: gzip -9 filas.tsv (resumen.py lee filas.tsv.gz)
while read -r f; do timeout 120 "$1" "$f" 5 1 >> filas.tsv 2>/dev/null || echo "$f" >> fallas.txt; done < lista.txt
echo LISTO >> fallas.txt
