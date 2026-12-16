// Reutilizacion de los bloques k-nomiales de la caja raiz en subcajas (fuera del solver).
// Para cada funcion puramente cuadratica (objetivo y restricciones sin simbolos de error en la raiz):
//   - en la raiz se buscan los bloques c_b (u_b^T z)^2 del cierre k-nomial y se guardan en las variables: u_b,i / r0_i;
//   - en cada subcaja (camino de D bisecciones desde la raiz) se acota el resto z^T Q z de tres formas, las tres
//     intersectadas con el termino a termino, como hace remainder_bound:
//       nuevo  busqueda k-nomial en la subcaja (lo que hace q2kn);
//       reuso  los bloques de la raiz reescalados, u_b,i r_i / r0_i, sin buscar;
//       mixto  los bloques de la raiz y, sobre lo que dejan, la busqueda.
//     La cota es knomial_blocks_bound, rigurosa para bloques cualesquiera.
// Salida (tabuladores): F instancia funcion politica profundidad  L_tt U_tt  L_nuevo U_nuevo  L_reuso U_reuso  L_mixto U_mixto
//                       T instancia n_evaluaciones  ns_nuevo ns_reuso ns_mixto ns_tt ns_eval
// uso: reuso sistema.bch [caminos por profundidad=10] [semilla=1]
#include <bits/stdc++.h>
#include "ibex.h"
#include "ibex_LinearizerQuad2.h"
using namespace std; using namespace ibex;
typedef chrono::steady_clock Clk;
static long ns(Clk::time_point a, Clk::time_point b) { return chrono::duration_cast<chrono::nanoseconds>(b - a).count(); }

struct XBlock { double c; vector<pair<int, double> > ux; };   // por variable: u_i / r0_i

int main(int argc, char** argv) {
	System sys(argv[1]);
	const int n = sys.nb_var, K = quad2::q2_kn_k();
	const int paths = argc > 2 ? atoi(argv[2]) : 10;
	mt19937 rng(argc > 3 ? atoi(argv[3]) : 1);
	uniform_real_distribution<double> U01(0, 1);
	const string inst = string(argv[1]).substr(string(argv[1]).find_last_of('/') + 1);
	const quad2::RoundUp round_up;
	vector<const Function*> fs; if (sys.goal) fs.push_back(sys.goal);
	for (int c = 0; c < sys.nb_ctr; c++) fs.push_back(&sys.ctrs[c].f);
	quad2::Eval E(n);
	long t_new = 0, t_re = 0, t_mix = 0, t_tt = 0, t_ev = 0, nev = 0;
	static const int depths[] = {2, 5, 10, 20, 40};
	for (size_t fi = 0; fi < fs.size(); fi++) {
		quad2::Tape T = quad2::Tape::build(*fs[fi]);
		Interval ev;
		if (!T.supported || !E.eval(T, sys.box, ev)) continue;
		if (E.nsym != n || E.result().Q.size() < 2) continue;              // con simbolos de error, o sin parte cuadratica
		// bloques de la raiz
		quad2::Vec H, Q, w; vector<int> ids; vector<KNomialBlock> blocks;
		quad2::SV nolin;
		int s = quad2::homog(nolin, E.result().Q, H, &ids);
		Q = H; w.assign(s, 2.0); knomial_rewrite(Q, w, s, K, blocks);
		vector<XBlock> xb;
		for (size_t b = 0; b < blocks.size(); b++) {
			XBlock X; X.c = blocks[b].c;
			for (int i = 0; i < s - 1; i++) if (blocks[b].u[i] != 0) { double m, r; quad2::mid_rad(sys.box[ids[i]], m, r); X.ux.push_back(make_pair(ids[i], blocks[b].u[i] / r)); }
			xb.push_back(X);
		}
		for (int pol = 0; pol < 2; pol++) for (int D : depths) for (int p = 0; p < paths; p++) {
			IntervalVector box(sys.box);
			vector<int> pref; for (int i = 0; i < n; i++) pref.push_back(i);
			shuffle(pref.begin(), pref.end(), rng); pref.resize(max(1, (n + 2) / 3));
			for (int d = 0; d < D; d++) {
				int i = (pol == 1 && U01(rng) < 0.85) ? pref[rng() % pref.size()] : (int) (rng() % n);
				const double m = box[i].mid();
				box[i] = U01(rng) < 0.5 ? Interval(box[i].lb(), m) : Interval(m, box[i].ub());
			}
			Clk::time_point c0 = Clk::now();
			if (!E.eval(T, box, ev)) continue;
			const quad2::QF& F = E.result();
			Clk::time_point c1 = Clk::now();
			static quad2::QF R; R.c = 0; R.lin.clear(); R.Q = F.Q;
			double L0, U0; quad2::qf_range(R, L0, U0, false);
			Clk::time_point c2 = Clk::now();
			vector<int> id2; quad2::Vec H2;
			const int s2 = quad2::homog(R.lin, R.Q, H2, &id2);
			double Ln, Un; quad2::knomial_interval(H2, s2, K, Ln, Un);
			Clk::time_point c3 = Clk::now();
			// bloques de la raiz en las coordenadas de esta caja
			static vector<KNomialBlock> rb; rb.resize(xb.size());
			quad2::homog(R.lin, R.Q, H2, &id2);                           // se cuenta en el reuso: tambien arma la matriz
			for (size_t b = 0; b < xb.size(); b++) {
				rb[b].c = xb[b].c; rb[b].u.assign(s2, 0.0);
				for (size_t q = 0; q < xb[b].ux.size(); q++) {
					const int pos = (int) (lower_bound(id2.begin(), id2.end(), xb[b].ux[q].first) - id2.begin());
					if (pos >= (int) id2.size() || id2[pos] != xb[b].ux[q].first) continue;
					double m, r; quad2::mid_rad(box[xb[b].ux[q].first], m, r);
					rb[b].u[pos] = xb[b].ux[q].second * r;
				}
			}
			double Lr, Ur; quad2::knomial_blocks_bound(H2, s2, rb, Lr, Ur);
			Clk::time_point c4 = Clk::now();
			// mixto: bloques de la raiz + busqueda sobre lo que dejan
			static quad2::Vec Qm, wm; static vector<KNomialBlock> mb;
			Qm = H2; wm.assign(s2, 2.0); mb.clear();
			for (size_t b = 0; b < rb.size(); b++) for (int i = 0; i < s2; i++) if (rb[b].u[i] != 0) { const double ci = rb[b].c * rb[b].u[i]; for (int j = 0; j < s2; j++) if (rb[b].u[j] != 0) Qm[i * s2 + j] -= ci * rb[b].u[j]; }
			knomial_rewrite(Qm, wm, s2, K, mb);
			for (size_t b = 0; b < rb.size(); b++) mb.push_back(rb[b]);
			double Lm, Um; quad2::knomial_blocks_bound(H2, s2, mb, Lm, Um);
			Clk::time_point c5 = Clk::now();
			t_ev += ns(c0, c1); t_tt += ns(c1, c2); t_new += ns(c2, c3); t_re += ns(c3, c4); t_mix += ns(c4, c5); nev++;
			printf("F\t%s\t%zu\t%d\t%d\t%.17g\t%.17g\t%.17g\t%.17g\t%.17g\t%.17g\t%.17g\t%.17g\n", inst.c_str(), fi, pol, D, L0, U0,
			       max(L0, Ln), min(U0, Un), max(L0, Lr), min(U0, Ur), max(L0, Lm), min(U0, Um));
		}
	}
	printf("T\t%s\t%ld\t%ld\t%ld\t%ld\t%ld\t%ld\n", inst.c_str(), nev, t_new, t_re, t_mix, t_tt, t_ev);
	return 0;
}
