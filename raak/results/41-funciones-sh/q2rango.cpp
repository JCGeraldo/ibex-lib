// Rango de la forma de grado 2 del objetivo de un .bch en su caja inicial, con cada cierre.
// Salida: ev_lo ev_hi (evaluacion por nodos) y, para q2, q2kn, q2pc, q2full, q2sq, q2pr:  lo hi
// (F.c + cierre de toda la forma, lineal incluida, ensanchado en g).
#include "ibex.h"
#include "ibex_LinearizerQuad2.h"
#include <cstdio>
using namespace ibex;
int main(int argc, char** argv) {
	System sys(argv[1]); const int n = sys.nb_var;
	quad2::Tape T = quad2::Tape::build(*sys.goal); if (!T.supported) { printf("NO_SOPORTADA\n"); return 1; }
	quad2::Eval E(n); E.track_sq = true; E.track_pr = true;
	Interval ev; if (!E.eval(T, sys.box, ev)) { printf("FALLA\n"); return 1; }
	const quad2::QF& F = E.result();
	printf("%.17g %.17g", ev.lb(), ev.ub());
	for (int fb = 0; fb < 6; fb++) { double L, U; quad2::remainder_bound(F, 0, (quad2::FinalBound) fb, L, U, &E.sqpool, &E.prpool); printf(" %.17g %.17g", (F.c + L) - F.g, (F.c + U) + F.g); }
	printf("\n");
	return 0;
}
