// intervalos de nuestras formas de grado 2 para el objetivo de un .bch, en la caja inicial o en las cajas de un archivo
// salida por caja: ev_lo ev_hi  y para cada cierre (q2 q2kn q2pc q2full): lo hi   (forma sola: c + cierre(lineal + Q) +- g)
#include "ibex.h"
#include "ibex_LinearizerQuad2.h"
#include <cstdio>
#include <fstream>
using namespace ibex; using namespace quad2;
int main(int argc, char** argv) {
	System sys(argv[1]); const int n = sys.nb_var;
	Tape T = Tape::build(*sys.goal); if (!T.supported) { printf("NO_SOPORTADA\n"); return 1; }
	quad2::Eval E(n); std::vector<IntervalVector> boxes;
	if (argc > 2) { std::ifstream in(argv[2]); for (;;) { IntervalVector b(n); bool ok = true; for (int i = 0; i < n; i++) { double lo, hi; if (!(in >> lo >> hi)) { ok = false; break; } b[i] = Interval(lo, hi); } if (!ok) break; boxes.push_back(b); } }
	else boxes.push_back(sys.box);
	for (size_t k = 0; k < boxes.size(); k++) {
		Interval ev; if (!E.eval(T, boxes[k], ev)) { printf("FALLA\n"); continue; }
		const QF& F = E.result();
		printf("%.17g %.17g", ev.lb(), ev.ub());
		for (int fb = 0; fb < 4; fb++) { double L, U; remainder_bound(F, 0, (FinalBound) fb, L, U); printf(" %.17g %.17g", (F.c + L) - F.g, (F.c + U) + F.g); }
		int nerr = 0; for (size_t i = 0; i < F.lin.size(); i++) if (F.lin[i].first >= n) nerr++;
		printf(" %d %zu\n", nerr, F.Q.size());
	}
	return 0;
}
