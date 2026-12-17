// Grosor de la fila que cada aritmetica saca de cada funcion de un problema (objetivo y restricciones), en la caja
// inicial y en subcajas (caminos de D bisecciones al azar desde la raiz). Toda fila es f(x) en c + a^T t + [L, U]; el
// grosor es U - L, la distancia vertical entre los dos hiperplanos. No depende de como se elija la parte lineal de
// cada aritmetica mas que a traves del resto.
//   S, SH, E     fAF2 de ibex-affine con affine_mode AF2, SH, EXACT (grosor = 2 err)
//   q2, q2kn, q2pr   formas de grado 2 con cierre termino a termino, k-nomial y con los bloques de la expresion
// Salida (tabuladores): instancia funcion profundidad  S SH E q2 q2kn q2pr  lineal  mag   (nan si la evaluacion falla;
// lineal = 1 si la forma de grado 2 no tiene parte cuadratica ni simbolos de error: el grosor es solo redondeo;
// mag = mayor valor absoluto de la funcion en la caja, por intervalos)
// uso: filas sistema.bch [caminos por profundidad=5] [semilla=1]
#include <bits/stdc++.h>
#include "ibex.h"
#include "ibex_Affine.h"
#include "ibex_KNomial.h"
#include "ibex_ExactMult.h"
#include "ibex_LinearizerQuad2.h"
using namespace std; using namespace ibex;

int main(int argc, char** argv) {
	System sys(argv[1]);
	const int n = sys.nb_var;
	const int paths = argc > 2 ? atoi(argv[2]) : 5;
	mt19937 rng(argc > 3 ? atoi(argv[3]) : 1);
	uniform_real_distribution<double> U01(0, 1);
	const string inst = string(argv[1]).substr(string(argv[1]).find_last_of('/') + 1);
	for (int i = 0; i < n; i++) if (sys.box[i].is_unbounded() || sys.box[i].is_empty()) { printf("#\t%s\tcaja no acotada\n", inst.c_str()); return 0; }
	vector<const Function*> fs; if (sys.goal) fs.push_back(sys.goal);
	for (int c = 0; c < sys.nb_ctr; c++) fs.push_back(&sys.ctrs[c].f);
	static const AffineMode modes[3] = {AFFINE_AF2, AFFINE_SH, AFFINE_EXACT};
	static const int depths[] = {0, 5, 10, 20};
	quad2::Eval E(n); E.track_sq = true; E.track_pr = true;
	const quad2::RoundUp round_up;
	for (size_t fi = 0; fi < fs.size(); fi++) {
		if (!fs[fi]->expr().dim.is_scalar()) continue;
		quad2::Tape T = quad2::Tape::build(*fs[fi]);
		Affine2Eval ev(*fs[fi]);
		for (int D : depths) for (int p = 0; p < (D == 0 ? 1 : paths); p++) {
			IntervalVector box(sys.box);
			for (int d = 0; d < D; d++) {
				const int i = (int) (rng() % n); const double mid = box[i].mid();
				if (!(box[i].diam() > 0)) continue;
				box[i] = U01(rng) < 0.5 ? Interval(box[i].lb(), mid) : Interval(mid, box[i].ub());
			}
			double th[6]; for (int k = 0; k < 6; k++) th[k] = NAN;
			for (int v = 0; v < 3; v++) {
				affine_mode() = modes[v]; knomial_max_k() = 0;
				try {
					pair<Domain*, TemplateDomain<AffineMain<AF_fAF2> >*> res = ev.eval(box, AffineVarMainVector<AF_fAF2>(box));
					const AffineMain<AF_fAF2>& af = res.second->i();
					if (af.is_active()) { double e = af.err(); for (int i = n; i < af.noise_count(); i++) e += fabs(af.noise(i)); th[v] = 2 * e; }
				} catch (...) {}
				affine_mode() = AFFINE_AF2;
			}
			Interval iv; int lineal = 0;
			if (T.supported && E.eval(T, box, iv)) {
				const quad2::QF& F = E.result();
				lineal = (F.Q.empty() && E.nsym == n) ? 1 : 0;
				static const quad2::FinalBound fbs[3] = {quad2::FB_TT, quad2::FB_KN, quad2::FB_PR};
				for (int k = 0; k < 3; k++) { double L, U; quad2::remainder_bound(F, n, fbs[k], L, U, &E.sqpool, &E.prpool); if (isfinite(L) && isfinite(U)) th[3 + k] = (U - L) + 2 * F.g; }
			}
			printf("%s\t%zu\t%d", inst.c_str(), fi, D);
			for (int k = 0; k < 6; k++) printf("\t%.9g", th[k]);
			printf("\t%d\t%.6g\n", lineal, fs[fi]->eval(box).mag());
		}
	}
	return 0;
}
