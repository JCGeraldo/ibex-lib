// diagnostico: ancho de ev, ancho del resto y termino de redondeo en cajas aleatorias a varias escalas.
// Compila con -DOLD contra las cabeceras del commit de origen y sin el contra las rigurosas.
// uso: diag <problema.bch> <cajas por escala>      salida: escala ctr ancho_ev ancho_resto redondeo nlin nQ
#include "ibex.h"
#include "ibex_LinearizerQuad2.h"
#include <cstdio>
#include <random>
using namespace ibex;
int main(int argc, char** argv) {
	System sys0(argv[1]); ExtendedSystem sys(sys0, 1e-8);
	const int nb = std::atoi(argv[2]); const int n = sys.nb_var;
	std::vector<quad2::Tape> tapes;
	for (int c = 0; c < sys.nb_ctr; c++) tapes.push_back(quad2::Tape::build(sys.ctrs[c].f));
	quad2::Eval E(n); std::mt19937 rng(7); std::uniform_real_distribution<double> U01(0, 1);
	const double scales[7] = {1, 1e-1, 1e-2, 1e-4, 1e-6, 1e-7, 1e-8};
	for (int si = 0; si < 7; si++) for (int b = 0; b < nb; b++) {
		IntervalVector box(n);
		for (int i = 0; i < n; i++) {
			Interval B = sys.box[i]; if (B.is_unbounded() || B.diam() > 1e6) B = Interval(-1e3, 1e3) & B;
			const double w = B.diam() * scales[si]; const double lo = B.lb() + (B.diam() - w) * U01(rng);
			box[i] = Interval(lo, lo + w) & B;
		}
		for (int c = 0; c < sys.nb_ctr; c++) {
			if (!tapes[c].supported) continue;
			Interval ev; quad2::QF F; double L, U, extra;
#ifdef OLD
			double mag; if (!E.eval(tapes[c], box, F, ev, mag)) { std::printf("%g %d FAIL\n", scales[si], c); continue; }
			quad2::remainder_bound(F, n, quad2::FB_TT, L, U);
			double scale = std::fabs(F.c), err = 0; for (size_t k = 0; k < F.lin.size(); k++) if (F.lin[k].first < n) { scale += std::fabs(F.lin[k].second); err += std::fabs(F.lin[k].second / box[F.lin[k].first].rad()) * std::pow(2, -50); }
			extra = err + quad2::QUAD2_MARGIN * (scale + mag + std::fabs(L) + std::fabs(U));
#else
			if (!E.eval(tapes[c], box, F, ev)) { std::printf("%g %d FAIL\n", scales[si], c); continue; }
			quad2::remainder_bound(F, n, quad2::FB_TT, L, U);
			extra = F.g;
#endif
			std::printf("%g %d %.9g %.9g %.6g %zu %zu\n", scales[si], c, ev.diam(), U - L, extra, F.lin.size(), F.Q.size());
		}
	}
}
