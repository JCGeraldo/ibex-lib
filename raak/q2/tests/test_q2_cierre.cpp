// Prueba del encierro final por bloques producto (doc/DISENO_RIGOR.md, seccion 8.1).
// Para cada matriz homogeneizada H (m x m) se piden los bloques a prodk_interval y se calcula la cota rigurosa
// [L, U] de z^T H z en [-1,1]^m con quad2::product_blocks_bound. Se compara con:
//
//   (A) la misma expresion en precision cuadruple (__float128):  sum_p SH(u_p, v_p) + TT(H - sum_p sym(u_p v_p^T)),
//       con el recorrido del zonotopo en orden angular exacto (el producto cruz de dobles es exacto en __float128).
//       La cota rigurosa debe contener esa referencia. Tolerancia de la referencia: 2^-90 por la magnitud
//       (sum |H_ij| + sum_p |u_p|_1 |v_p|_1); el redondeo en dobles es del orden de 2^-52.
//   (B) puntos z de [-1,1]^m (vertices y diadicos): z^T H z en precision cuadruple debe estar en [L, U]. No depende
//       de los bloques: detecta errores de indices o de factores.
//
// Uso: test_q2_cierre <sistema.bch> [cajas=100] [fb=2] [ext=0|1] [puntos=20] [control=0|1] [semilla=1]
//      test_q2_cierre --aleatorio   [matrices=20000] [fb=2] [puntos=20] [control=0|1] [semilla=1]
//   fb       2 pares + soporte completo (q2pc), 3 pares + triples + completo (q2full)
//   control  1: la cota que se prueba es la de prodk_interval en dobles, sin margen. La prueba DEBE fallar.
#include "ibex.h"
#include "ibex_LinearizerQuad2.h"
#include <cstdio>
#include <cstring>
#include <random>
using namespace ibex;
typedef __float128 Q128;
typedef std::vector<double> Vec;
static Q128 qabs(Q128 x) { return x < 0 ? -x : x; }

// rango de (u^T z)(v^T z) en precision cuadruple
static void sh_quad(const prodk::Block& B, Q128& lo, Q128& hi) {
	struct G { double u, v; };
	G g[prodk::MAXS]; int k = 0;
	for (int i = 0; i < B.s; i++) {
		double u = B.u[i], v = B.v[i];
		if (u == 0 && v == 0) continue;
		if (u < 0 || (u == 0 && v < 0)) { u = -u; v = -v; }
		g[k].u = u; g[k].v = v; k++;
	}
	lo = hi = 0;
	if (k == 0) return;
	std::sort(g, g + k, [](const G& a, const G& b) { return (Q128) a.u * (Q128) b.v - (Q128) a.v * (Q128) b.u > 0; });
	Q128 pu = 0, pv = 0;
	for (int i = 0; i < k; i++) { pu -= g[i].u; pv -= g[i].v; }
	lo = hi = pu * pv;
	for (int sgn = 0; sgn < 2; sgn++) {
		const Q128 f = sgn == 0 ? 2 : -2;
		for (int i = 0; i < k; i++) {
			const Q128 du = f * g[i].u, dv = f * g[i].v, qu = pu + du, qv = pv + dv;
			Q128 val = qu * qv; if (val < lo) lo = val; if (val > hi) hi = val;
			const Q128 A = du * dv;
			if (A != 0) {
				const Q128 Bq = pu * dv + pv * du, t = -Bq / (2 * A);
				if (t > 0 && t < 1) { val = pu * pv - Bq * Bq / (4 * A); if (val < lo) lo = val; if (val > hi) hi = val; }
			}
			pu = qu; pv = qv;
		}
	}
}

struct Stats {
	long mats = 0, with_blocks = 0, blocks = 0, bad_ref = 0, points = 0, bad_point = 0, inside = 0, nofinite = 0;
	double max_ex_mag = 0, max_ex_wid = 0, sum_ex_wid = 0; long n_wid = 0;
};

static void check(const Vec& H, int m, int fb, int np, int control, std::mt19937& rng, Stats& st) {
	static std::vector<prodk::Block> blocks;
	static std::vector<Q128> R, z;
	std::uniform_real_distribution<double> U01(0, 1);
	const prodk::Result res = prodk::prodk_interval(H, m, true, fb == 3 ? 40 : 0, 12, &blocks);
	double L, U;
	quad2::product_blocks_bound(H, m, blocks, L, U);
	st.mats++; st.blocks += (long) blocks.size(); if (!blocks.empty()) st.with_blocks++;
	if (!std::isfinite(L) || !std::isfinite(U)) { st.nofinite++; return; }
	// (A) referencia
	R.assign(m * m, 0); Q128 mag = 0, Lq = 0, Uq = 0;
	for (int i = 0; i < m * m; i++) { R[i] = H[i]; mag += qabs(R[i]); }
	for (size_t b = 0; b < blocks.size(); b++) {
		const prodk::Block& B = blocks[b];
		Q128 lo, hi, su = 0, sv = 0; sh_quad(B, lo, hi); Lq += lo; Uq += hi;
		for (int i = 0; i < B.s; i++) { su += std::fabs(B.u[i]); sv += std::fabs(B.v[i]); }
		mag += su * sv;
		for (int i = 0; i < B.s; i++) for (int j = 0; j < B.s; j++)
			R[B.S[i] * m + B.S[j]] -= ((Q128) B.u[i] * B.v[j] + (Q128) B.v[i] * B.u[j]) / 2;
	}
	for (int i = 0; i < m; i++) for (int j = i; j < m; j++) {
		const Q128 r = R[i * m + j];
		if (i == j) { if (r > 0) Uq += r; else Lq += r; } else { Uq += 2 * qabs(r); Lq -= 2 * qabs(r); }
	}
	const Q128 tol = mag * 8.077935669463161e-28;      // 2^-90
	const double Lt = control ? res.L : L, Ut = control ? res.U : U;
	if ((Q128) Ut < Uq - tol || (Q128) Lt > Lq + tol) {
		if (st.bad_ref++ < 5) std::printf("COTA por dentro de la referencia: m=%d bloques=%zu U-Uq=%.3g Lq-L=%.3g magnitud=%.3g\n",
		                                  m, blocks.size(), (double) ((Q128) Ut - Uq), (double) (Lq - (Q128) Lt), (double) mag);
	}
	if ((Q128) res.U < Uq - tol || (Q128) res.L > Lq + tol) st.inside++;
	if (mag > 0) {
		const double ex = (double) (((Q128) U - Uq > Lq - (Q128) L ? (Q128) U - Uq : Lq - (Q128) L));
		st.max_ex_mag = std::max(st.max_ex_mag, ex / (double) mag);
		const double wid = (double) (Uq - Lq);
		if (wid > 0) { st.max_ex_wid = std::max(st.max_ex_wid, ex / wid); st.sum_ex_wid += ex / wid; st.n_wid++; }
	}
	// (B) puntos
	for (int s = 0; s < np; s++) {
		z.assign(m, 0);
		const bool vertex = U01(rng) < 0.5;
		for (int i = 0; i < m; i++) {
			const double t = U01(rng);
			const long kz = (vertex || t < 0.3) ? (U01(rng) < 0.5 ? -(1L << 20) : (1L << 20)) : (long) std::floor((2 * U01(rng) - 1) * (1L << 20));
			z[i] = (Q128) kz / (Q128) (1L << 20);
		}
		Q128 q = 0;
		for (int i = 0; i < m; i++) for (int j = 0; j < m; j++) q += (Q128) H[i * m + j] * z[i] * z[j];
		st.points++;
		if (q > (Q128) Ut + tol || q < (Q128) Lt - tol) {
			if (st.bad_point++ < 5) std::printf("PUNTO fuera de la cota: m=%d valor=%.17g cota=[%.17g, %.17g]\n", m, (double) q, Lt, Ut);
		}
	}
}

static void random_matrix(std::mt19937& rng, Vec& H, int& m) {
	std::uniform_real_distribution<double> U01(0, 1), S(-1, 1);
	m = 2 + (int) (U01(rng) * 13);            // 2..14
	H.assign(m * m, 0.0);
	const int type = (int) (U01(rng) * 5);
	auto addsym = [&](int i, int j, double v) { if (i == j) H[i * m + i] += v; else { H[i * m + j] += 0.5 * v; H[j * m + i] += 0.5 * v; } };
	auto randvec = [&](Vec& a, double dens) { a.assign(m, 0.0); for (int i = 0; i < m; i++) if (U01(rng) < dens) a[i] = S(rng); };
	Vec a, b;
	if (type == 0) { for (int i = 0; i < m; i++) for (int j = i; j < m; j++) addsym(i, j, S(rng)); }
	else if (type == 1) {                      // suma de productos
		const int p = 1 + (int) (U01(rng) * 4);
		for (int k = 0; k < p; k++) { randvec(a, 0.7); randvec(b, 0.7); for (int i = 0; i < m; i++) for (int j = 0; j < m; j++) H[i * m + j] += 0.5 * (a[i] * b[j] + b[i] * a[j]); }
	} else if (type == 2) {                    // cuadrado mas ruido
		randvec(a, 0.8); const double sg = U01(rng) < 0.5 ? -1 : 1;
		for (int i = 0; i < m; i++) for (int j = 0; j < m; j++) H[i * m + j] += sg * a[i] * a[j];
		for (int i = 0; i < m; i++) for (int j = i; j < m; j++) if (U01(rng) < 0.3) addsym(i, j, 1e-3 * S(rng));
	} else if (type == 3) {                    // rala con diagonal
		for (int i = 0; i < m; i++) { if (U01(rng) < 0.7) H[i * m + i] = S(rng); for (int j = i + 1; j < m; j++) if (U01(rng) < 0.25) addsym(i, j, S(rng)); }
	} else {                                   // factores casi paralelos
		randvec(a, 0.9); b = a; const double lam = S(rng);
		for (int i = 0; i < m; i++) b[i] = lam * a[i] * (1 + 1e-15 * (int) (S(rng) * 8));
		for (int i = 0; i < m; i++) for (int j = 0; j < m; j++) H[i * m + j] += 0.5 * (a[i] * b[j] + b[i] * a[j]);
	}
	for (int i = 0; i < m; i++) for (int j = i + 1; j < m; j++) H[j * m + i] = H[i * m + j];     // simetrica exacta
	if (U01(rng) < 0.3) {                      // escalas distintas por simbolo
		Vec d(m); for (int i = 0; i < m; i++) d[i] = std::pow(10.0, 8 * S(rng));
		for (int i = 0; i < m; i++) for (int j = 0; j < m; j++) H[i * m + j] *= d[i] * d[j];
		for (int i = 0; i < m; i++) for (int j = i + 1; j < m; j++) H[j * m + i] = H[i * m + j];
	}
	if (U01(rng) < 0.2) { const double sc = std::pow(10.0, 100 * S(rng)); for (int i = 0; i < m * m; i++) H[i] *= sc; }
}

int main(int argc, char** argv) {
	if (argc < 2) { std::printf("uso: %s sistema.bch [cajas] [fb] [ext] [puntos] [control] [semilla]\n     %s --aleatorio [matrices] [fb] [puntos] [control] [semilla]\n", argv[0], argv[0]); return 2; }
	const quad2::RoundUp round_up;
	Stats st; Vec H;
	if (!std::strcmp(argv[1], "--aleatorio")) {
		const long nm = argc > 2 ? std::atol(argv[2]) : 20000;
		const int fb = argc > 3 ? std::atoi(argv[3]) : 2, np = argc > 4 ? std::atoi(argv[4]) : 20;
		const int control = argc > 5 ? std::atoi(argv[5]) : 0;
		std::mt19937 rng(argc > 6 ? std::atoi(argv[6]) : 1);
		for (long k = 0; k < nm; k++) { int m; random_matrix(rng, H, m); check(H, m, fb, np, control, rng, st); }
	} else {
		System sys0(argv[1]);
		const int nb = argc > 2 ? std::atoi(argv[2]) : 100;
		const int fb = argc > 3 ? std::atoi(argv[3]) : 2;
		const bool ext = argc > 4 && std::atoi(argv[4]) != 0;
		const int np = argc > 5 ? std::atoi(argv[5]) : 20;
		const int control = argc > 6 ? std::atoi(argv[6]) : 0;
		std::mt19937 rng(argc > 7 ? std::atoi(argv[7]) : 1);
		std::uniform_real_distribution<double> U01(0, 1);
		ExtendedSystem* es = ext ? new ExtendedSystem(sys0, 1e-8) : NULL;
		const System& sys = ext ? (const System&) *es : sys0;
		const int n = sys.nb_var;
		std::vector<quad2::Tape> tapes;
		for (int c = 0; c < sys.nb_ctr; c++) tapes.push_back(quad2::Tape::build(sys.ctrs[c].f));
		quad2::Eval E(n);
		quad2::SV lin;
		for (int b = 0; b < nb; b++) {
			IntervalVector box(n);
			const double scale = std::pow(10.0, -6 * U01(rng));
			for (int i = 0; i < n; i++) {
				Interval B = sys.box[i] & Interval(-1e4, 1e4);
				if (B.is_empty()) B = Interval(sys.box[i].mid());
				const double w = B.diam() * scale, lo = B.lb() + (B.diam() - w) * U01(rng);
				box[i] = Interval(lo, lo + w) & B;
				if (box[i].is_empty()) box[i] = Interval(B.mid());
			}
			for (int c = 0; c < sys.nb_ctr; c++) {
				if (!tapes[c].supported) continue;
				Interval ev;
				if (!E.eval(tapes[c], box, ev)) continue;
				const quad2::QF& F = E.result();
				if (F.Q.empty()) continue;
				lin.clear();
				for (size_t k = 0; k < F.lin.size(); k++) if (F.lin[k].first >= n) lin.push_back(F.lin[k]);
				const int s = quad2::homog(lin, F.Q, H);
				check(H, s, fb, np, control, rng, st);
			}
		}
	}
	std::printf("matrices=%ld con_bloques=%ld bloques=%ld no_finitas=%ld\n", st.mats, st.with_blocks, st.blocks, st.nofinite);
	std::printf("(A) cota_por_dentro=%ld  dobles_por_dentro=%ld  exceso/magnitud max=%.3g  exceso/ancho max=%.3g media=%.3g\n",
	            st.bad_ref, st.inside, st.max_ex_mag, st.max_ex_wid, st.n_wid ? st.sum_ex_wid / st.n_wid : 0.0);
	std::printf("(B) puntos=%ld punto_fuera=%ld\n", st.points, st.bad_point);
	const long malas = st.bad_ref + st.bad_point;
	std::printf("%s\n", malas == 0 ? "RESULTADO: sin fallas" : "RESULTADO: CON FALLAS");
	return malas == 0 ? 0 : 1;
}
