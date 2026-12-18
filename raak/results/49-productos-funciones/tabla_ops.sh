#!/usr/bin/env bash
# Grosor de la fila del objetivo en la caja inicial, para los ejemplos de operadores/: E, q2kn, y q2pr sin opciones y con cada opcion.
D=$(cd "$(dirname "$0")" && pwd); F=${FILAS:-$D/bin/filas}
g() { env "$@" "$F" "$f" 1 1 2>/dev/null | awk -F'\t' '$2==0 && $3==0 {print $6, $8, $9; exit}'; }
printf "%-12s %-34s %-12s %9s %9s %9s %9s %9s %9s %9s\n" ejemplo objetivo caja E q2kn q2pr PR_LIN FLAT LIN+FLAT +PR_SYM=3
for f in "$D"/operadores/*.bch; do
  n=$(basename "$f" .bch); obj=$(command grep minimize "$f" | sed 's/minimize //; s/;//'); box=$(command grep -m1 " in " "$f" | sed 's/.* in //; s/;//')
  set -- $(g X=0); e=$1; kn=$2; pr=$3
  set -- $(g Q2_PR_LIN=1); a=$3; set -- $(g Q2_FLAT=1); b=$3; set -- $(g Q2_PR_LIN=1 Q2_FLAT=1); c=$3; set -- $(g Q2_PR_LIN=1 Q2_FLAT=1 Q2_PR_SYM=3); d=$3
  printf "%-12s %-34s %-12s %9.5g %9.5g %9.5g %9.5g %9.5g %9.5g %9.5g\n" "$n" "$obj" "$box" $e $kn $pr $a $b $c $d
done
