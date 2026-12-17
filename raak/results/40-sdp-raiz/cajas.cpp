// Subcajas para medir la dominancia diagonal por SDP fuera del solver (sdp.py). Para cada funcion puramente
// cuadratica (objetivo y restricciones sin simbolos de error en la raiz) escribe la matriz del resto en la caja raiz y,
// para cada subcaja (camino de D bisecciones desde la raiz, D = 0, 2, 5, 10, 20, 40), los radios de las variables y
// tres cotas rigurosas del resto z^T Q z, intersectadas con el termino a termino como hace remainder_bound:
//   tt     termino a termino;   kn  busqueda k-nomial en la subcaja (q2kn);   reuso  bloques k-nomiales de la raiz.
// Los caminos son los de ../39-reuso-bloques/reuso.cpp (misma semilla, mismo orden), mas la raiz.
// Salida (tabuladores):
//   M instancia funcion m  id_1..id_m  r0_1..r0_m  Q_11 Q_12 .. Q_mm     (Q simetrica: z^T Q z, en la caja raiz)
//   B instancia funcion politica profundidad  r_1..r_m  L_tt U_tt  L_kn U_kn  L_reuso U_reuso
// uso: cajas sistema.bch [caminos por profundidad=10] [semilla=1]
#include <bits/stdc++.h>
#include "ibex.h"
#include "ibex_LinearizerQuad2.h"
using namespace std; using namespace ibex;
struct XBlock { double c; vector<pair<int, double> > ux; };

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
	static const int depths[] = {2, 5, 10, 20, 40};
	for (size_t fi = 0; fi < fs.size(); fi++) {
		quad2::Tape T = quad2::Tape::build(*fs[fi]);
		Interval ev;
		if (!T.supported || !E.eval(T, sys.box, ev)) continue;
		if (E.nsym != n || E.result().Q.size() < 2) continue;
		quad2::Vec H, Q, w; vector<int> ids; vector<KNomialBlock> blocks; quad2::SV nolin;
		const int s = quad2::homog(nolin, E.result().Q, H, &ids), m = s - 1;
		Q = H; w.assign(s, 2.0); knomial_rewrite(Q, w, s, K, blocks);
		vector<XBlock> xb;
		for (size_t b = 0; b < blocks.size(); b++) {
			XBlock X; X.c = blocks[b].c;
			for (int i = 0; i < m; i++) if (blocks[b].u[i] != 0) { double mm, r; quad2::mid_rad(sys.box[ids[i]], mm, r); X.ux.push_back(make_pair(ids[i], blocks[b].u[i] / r)); }
			xb.push_back(X);
		}
		printf("M\t%s\t%zu\t%d", inst.c_str(), fi, m);
		for (int i = 0; i < m; i++) printf("\t%d", ids[i]);
		for (int i = 0; i < m; i++) { double mm, r; quad2::mid_rad(sys.box[ids[i]], mm, r); printf("\t%.17g", r); }
		for (int i = 0; i < m; i++) for (int j = 0; j < m; j++) printf("\t%.17g", 0.5 * (H[i * s + j] + H[j * s + i]));
		printf("\n");
		for (int pol = -1; pol < 2; pol++) for (int D : depths) for (int p = 0; p < paths; p++) {
			if (pol == -1 && (D != depths[0] || p > 0)) continue;       // la raiz, una vez (politica -1, profundidad 0)
			IntervalVector box(sys.box);
			if (pol >= 0) {
				vector<int> pref; for (int i = 0; i < n; i++) pref.push_back(i);
				shuffle(pref.begin(), pref.end(), rng); pref.resize(max(1, (n + 2) / 3));
				for (int d = 0; d < D; d++) {
					int i = (pol == 1 && U01(rng) < 0.85) ? pref[rng() % pref.size()] : (int) (rng() % n);
					const double mid = box[i].mid();
					box[i] = U01(rng) < 0.5 ? Interval(box[i].lb(), mid) : Interval(mid, box[i].ub());
				}
			}
			if (!E.eval(T, box, ev)) continue;
			static quad2::QF R; R.c = 0; R.lin.clear(); R.Q = E.result().Q;
			double L0, U0; quad2::qf_range(R, L0, U0, false);
			vector<int> id2; quad2::Vec H2;
			const int s2 = quad2::homog(R.lin, R.Q, H2, &id2);
			if (id2 != ids) continue;                                    // mismas variables que en la raiz
			double Ln, Un; quad2::knomial_interval(H2, s2, K, Ln, Un);
			static vector<KNomialBlock> rb; rb.resize(xb.size());
			for (size_t b = 0; b < xb.size(); b++) {
				rb[b].c = xb[b].c; rb[b].u.assign(s2, 0.0);
				for (size_t q = 0; q < xb[b].ux.size(); q++) {
					const int pos = (int) (lower_bound(id2.begin(), id2.end(), xb[b].ux[q].first) - id2.begin());
					double mm, r; quad2::mid_rad(box[xb[b].ux[q].first], mm, r);
					rb[b].u[pos] = xb[b].ux[q].second * r;
				}
			}
			double Lr, Ur; quad2::knomial_blocks_bound(H2, s2, rb, Lr, Ur);
			printf("B\t%s\t%zu\t%d\t%d", inst.c_str(), fi, pol, pol < 0 ? 0 : D);
			for (int i = 0; i < m; i++) { double mm, r; quad2::mid_rad(box[ids[i]], mm, r); printf("\t%.17g", r); }
			printf("\t%.17g\t%.17g\t%.17g\t%.17g\t%.17g\t%.17g\n", L0, U0, max(L0, Ln), min(U0, Un), max(L0, Lr), min(U0, Ur));
		}
	}
	return 0;
}
