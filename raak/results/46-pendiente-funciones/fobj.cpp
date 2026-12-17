// Para cada funcion de un problema (objetivo y restricciones), en la caja inicial y en subcajas al azar: la cota
// inferior y la superior que da la fila sola sobre la caja, c -+ sum|a| + L/U, con E y con q2kn, y el grosor U - L.
// Salida: instancia funcion profundidad  inf_E sup_E grosor_E  inf_q2 sup_q2 grosor_q2  inf_intervalos sup_intervalos
// uso: fobj sistema.bch [caminos=20] [semilla=1]
#include <bits/stdc++.h>
#include "ibex.h"
#include "ibex_Affine.h"
#include "ibex_KNomial.h"
#include "ibex_ExactMult.h"
#include "ibex_LinearizerQuad2.h"
using namespace std; using namespace ibex;
int main(int argc, char** argv) {
	System sys(argv[1]); const int n = sys.nb_var;
	const int paths = argc > 2 ? atoi(argv[2]) : 20; mt19937 rng(argc > 3 ? atoi(argv[3]) : 1);
	uniform_real_distribution<double> U01(0, 1);
	const string inst = string(argv[1]).substr(string(argv[1]).find_last_of('/') + 1);
	vector<const Function*> fs; if (sys.goal) fs.push_back(sys.goal);
	for (int c = 0; c < sys.nb_ctr; c++) fs.push_back(&sys.ctrs[c].f);
	static const int depths[] = {0, 5, 10, 20, 40, 80};
	quad2::Eval E(n); const quad2::RoundUp round_up;
	for (size_t fi = 0; fi < fs.size(); fi++) {
		if (!fs[fi]->expr().dim.is_scalar()) continue;
		quad2::Tape T = quad2::Tape::build(*fs[fi]); Affine2Eval ev(*fs[fi]);
		for (int D : depths) for (int p = 0; p < (D == 0 ? 1 : paths); p++) {
			IntervalVector box(sys.box);
			for (int d = 0; d < D; d++) { const int i = (int) (rng() % n); const double mid = box[i].mid(); if (!(box[i].diam() > 0)) continue;
				box[i] = U01(rng) < 0.5 ? Interval(box[i].lb(), mid) : Interval(mid, box[i].ub()); }
			double r[6]; for (int k = 0; k < 6; k++) r[k] = NAN;
			affine_mode() = AFFINE_EXACT; knomial_max_k() = 0;
			try { pair<Domain*, TemplateDomain<AffineMain<AF_fAF2> >*> res = ev.eval(box, AffineVarMainVector<AF_fAF2>(box));
				const AffineMain<AF_fAF2>& af = res.second->i();
				if (af.is_active()) { double sa = 0, e = af.err(); for (int i = 0; i < af.noise_count(); i++) { if (i < n) sa += fabs(af.noise(i)); else e += fabs(af.noise(i)); }
					r[0] = af.mid() - sa - e; r[1] = af.mid() + sa + e; r[2] = 2 * e; } } catch (...) {}
			affine_mode() = AFFINE_AF2;
			Interval iv;
			if (T.supported && E.eval(T, box, iv)) { const quad2::QF& F = E.result();
				double sa = 0; for (size_t i = 0; i < F.lin.size(); i++) if (F.lin[i].first < n) sa += fabs(F.lin[i].second);
				double L, U; quad2::remainder_bound(F, n, quad2::FB_KN, L, U);
				r[3] = F.c - sa + L - F.g; r[4] = F.c + sa + U + F.g; r[5] = (U - L) + 2 * F.g; }
			const Interval nat = fs[fi]->eval(box);
			printf("%s\t%zu\t%d", inst.c_str(), fi, D); for (int k = 0; k < 6; k++) printf("\t%.12g", r[k]); printf("\t%.12g\t%.12g\n", nat.lb(), nat.ub());
		}
	}
	return 0;
}
