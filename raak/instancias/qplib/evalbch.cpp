// Comprueba un .bch convertido por qplib2bch.py: lee por la entrada estandar los puntos de "qplib2bch.py --puntos"
// (x1..xn, objetivo, residuo de cada restriccion escrita) y los compara con IBEX evaluando el .bch en cada punto.
// Imprime: instancia, variables, restricciones, puntos, mayor diferencia relativa del objetivo y de los residuos.
// uso: python3 qplib2bch.py --puntos X.qplib 20 1 | evalbch X.bch
#include <bits/stdc++.h>
#include "ibex.h"
using namespace std; using namespace ibex;
int main(int argc, char** argv) {
	System sys(argv[1]);
	const int n = sys.nb_var, m = sys.nb_ctr;
	double dfo = 0, dg = 0; int np = 0; string line;
	while (getline(cin, line)) {
		istringstream is(line); vector<double> v; double t; while (is >> t) v.push_back(t);
		if ((int) v.size() != n + 1 + m) { printf("%s: %zu valores en la linea, se esperaban %d\n", argv[1], v.size(), n + 1 + m); return 1; }
		IntervalVector x(n); for (int i = 0; i < n; i++) x[i] = Interval(v[i]);
		const double f = sys.goal->eval(x).mid();
		dfo = max(dfo, fabs(f - v[n]) / max(1.0, fabs(v[n])));
		for (int c = 0; c < m; c++) { const double g = sys.ctrs[c].f.eval(x).mid(); dg = max(dg, fabs(g - v[n + 1 + c]) / max(1.0, fabs(v[n + 1 + c]))); }
		np++;
	}
	printf("%s n=%d m=%d puntos=%d dif_objetivo=%.2e dif_restricciones=%.2e %s\n", argv[1], n, m, np, dfo, dg, (dfo < 1e-9 && dg < 1e-9 && np > 0) ? "OK" : "DIFIERE");
	return 0;
}
