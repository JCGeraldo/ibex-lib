// Prueba de contencion de las formas de grado 2 (doc/DISENO_RIGOR.md, seccion 10), nodo por nodo y sin margen.
// Para cada restriccion con cinta, en cajas aleatorias dentro de la caja inicial:
//
//   (I)  con intervalos, en puntos x de la caja: el valor del nodo f_k(x) (la cinta evaluada por intervalos en el
//        punto) debe intersectar  c + a^T z + z^T Q z + [-g, g]  con z_i = (x_i - m_i)/r_i en las variables y los
//        simbolos de error libres en [-1, 1], y debe intersectar el intervalo d_k del nodo. En la raiz se comprueba
//        ademas la fila del linearizador: f(x) - rho.x en (c - centro) + [L - err, U + err].
//        Una falla es un error seguro (los dos lados son encierros).
//   (II) en precision cuadruple (__float128), en los nodos polinomiales cuya forma no tiene simbolos de error
//        (grado <= 2 en las variables): |f_k(x) - (c + a^T z + z^T Q z)| <= g, con x_i = m_i + r_i z_i y z_i
//        diadico en [-1, 1]. Mide el redondeo real frente a su cota g. Tolerancia de la referencia: 2^-90 relativo
//        a la magnitud de los terminos (el redondeo en dobles es del orden de 2^-52).
//
// Uso: test_q2_contencion <sistema.bch> [cajas=200] [puntos por caja=20] [fb=0] [ext=0|1] [control=0|1|2] [semilla=1]
//   fb       encierro final de la fila: 0 termino a termino, 1 k-nomial, 2 bloques producto, 3 bloques con triples,
//            4 k-nomial con los cuadrados de la expresion (q2sq), 5 con cuadrados y productos (q2pr)
//   ext=1    sistema extendido de ibexopt (objetivo como restriccion)
//   control  0 prueba normal; 1 toma g = 0; 2 reduce los simbolos de error a [-0.9, 0.9]. Con 1 y 2 la prueba
//            DEBE encontrar fallas: es el control de que detecta una cota insuficiente.
#include "ibex.h"
#include "ibex_LinearizerQuad2.h"
#include <cstdio>
#include <random>
using namespace ibex;
using quad2::QF; using quad2::Node;
typedef __float128 Q128;
static Q128 qabs(Q128 x) { return x < 0 ? -x : x; }

int main(int argc, char** argv) {
	if (argc < 2) { std::printf("uso: %s sistema.bch [cajas] [puntos] [fb] [ext] [control] [semilla]\n", argv[0]); return 2; }
	System sys0(argv[1]);
	const int nb = argc > 2 ? std::atoi(argv[2]) : 200;
	const int np = argc > 3 ? std::atoi(argv[3]) : 20;
	const quad2::FinalBound fb = (quad2::FinalBound) (argc > 4 ? std::atoi(argv[4]) : 0);
	const bool ext = argc > 5 && std::atoi(argv[5]) != 0;
	const int control = argc > 6 ? std::atoi(argv[6]) : 0;
	const unsigned seed = argc > 7 ? std::atoi(argv[7]) : 1;
	ExtendedSystem* es = ext ? new ExtendedSystem(sys0, 1e-8) : NULL;
	const System& sys = ext ? (const System&) *es : sys0;
	const int n = sys.nb_var;
	const quad2::RoundUp round_up;
	std::vector<quad2::Tape> tapes;
	for (int c = 0; c < sys.nb_ctr; c++) tapes.push_back(quad2::Tape::build(sys.ctrs[c].f));
	std::mt19937 rng(seed);
	std::uniform_real_distribution<double> U01(0, 1);
	const Interval ERR = control == 2 ? Interval(-0.9, 0.9) : Interval(-1, 1);

	long evals = 0, fallidas = 0, chk1 = 0, bad_form = 0, bad_d = 0, bad_row = 0, rows = 0;
	long chk2 = 0, bad2 = 0, nonzero2 = 0;
	double max_ratio = 0, max_g_rel = 0;
	quad2::Eval E(n);
	E.track_sq = (fb == quad2::FB_SQ || fb == quad2::FB_PR);
	E.track_pr = (fb == quad2::FB_PR);
	std::vector<Interval> P, Z;
	std::vector<Q128> PQ, ZQ; std::vector<char> poly;
	for (int b = 0; b < nb; b++) {
		IntervalVector box(n);
		const double scale = std::pow(10.0, -6 * U01(rng));
		for (int i = 0; i < n; i++) {
			Interval B = sys.box[i] & Interval(-1e4, 1e4);
			if (B.is_empty()) B = Interval(sys.box[i].mid());
			const double w = B.diam() * scale;
			const double lo = B.lb() + (B.diam() - w) * U01(rng);
			box[i] = Interval(lo, lo + w) & B;
			if (box[i].is_empty() || U01(rng) < 0.05) box[i] = Interval(B.lb() + B.diam() * U01(rng)) & B;   // a veces, fija
			if (box[i].is_empty()) box[i] = Interval(B.mid());
		}
		for (int c = 0; c < sys.nb_ctr; c++) {
			if (!tapes[c].supported) continue;
			const quad2::Tape& T = tapes[c];
			Interval ev;
			evals++;
			if (!E.eval(T, box, ev)) { fallidas++; continue; }
			const size_t nn = T.nodes.size();
			const QF& F = E.result();
			if (F.c != 0) max_g_rel = std::max(max_g_rel, F.g / (std::fabs(F.c) + F.nl + F.nq));
			// fila del linearizador (mismas cuentas que LinearizerQuad2::linearize)
			std::vector<double> a(n, 0.0), row(n, 0.0);
			for (size_t k = 0; k < F.lin.size(); k++) if (F.lin[k].first < n) a[F.lin[k].first] = F.lin[k].second;
			bool row_ok = true; Interval center(0.0); double err = control == 1 ? 0.0 : F.g;
			for (int i = 0; i < n && row_ok; i++) {
				if (a[i] == 0) continue;
				double m, r; quad2::mid_rad(box[i], m, r);
				if (r == 0) { row_ok = false; continue; }
				row[i] = a[i] / r;
				if (!std::isfinite(row[i])) { row_ok = false; continue; }
				center += Interval(row[i]) * m;
				if (control != 1) err += (Interval(a[i]) - Interval(row[i]) * r).mag();
			}
			double L = 0, Uu = 0;
			if (row_ok) { quad2::remainder_bound(F, n, fb, L, Uu, &E.sqpool, &E.prpool); row_ok = std::isfinite(L) && std::isfinite(Uu) && std::isfinite(err); }
			if (control == 2) { L *= 0.9; Uu *= 0.9; }
			std::vector<double> xm(n), xr(n);
			for (int i = 0; i < n; i++) quad2::mid_rad(box[i], xm[i], xr[i]);

			// nodos polinomiales (para II)
			poly.assign(nn, 0);
			for (size_t k = 0; k < nn; k++) {
				const Node& N = T.nodes[k];
				if (N.op == quad2::V || N.op == quad2::C) poly[k] = 1;
				else if (N.op == quad2::NEG) poly[k] = poly[N.a];
				else if (N.op == quad2::ADD || N.op == quad2::SUB || N.op == quad2::MUL) poly[k] = poly[N.a] && poly[N.b];
				if (poly[k]) {
					const QF& G = E.v[k];
					for (size_t q = 0; q < G.lin.size(); q++) if (G.lin[q].first >= n) poly[k] = 2;       // con simbolos de error
					for (size_t q = 0; q < G.Q.size(); q++) if (quad2::qj(G.Q[q].first) >= n) poly[k] = 2;
				}
			}

			for (int s = 0; s < np; s++) {
				// ---------- (I) intervalos, x doble en la caja
				Vector x(n);
				for (int i = 0; i < n; i++) {
					const double u = U01(rng), t = U01(rng);
					x[i] = t < 0.15 ? box[i].lb() : t < 0.30 ? box[i].ub() : box[i].lb() + u * box[i].diam();
					if (x[i] < box[i].lb()) x[i] = box[i].lb();
					if (x[i] > box[i].ub()) x[i] = box[i].ub();
				}
				P.assign(nn, Interval::EMPTY_SET);
				Z.assign(E.nsym, ERR);
				for (int i = 0; i < n; i++) Z[i] = xr[i] > 0 ? ((Interval(x[i]) - xm[i]) / xr[i]) & Interval(-1, 1) : Interval(0.0);
				for (size_t k = 0; k < nn; k++) {
					const Node& N = T.nodes[k];
					Interval p;
					switch (N.op) {
					case quad2::V: p = Interval(x[N.a]); break;
					case quad2::C: p = Interval(N.c); break;
					case quad2::CI: p = Interval(N.c, N.d); break;
					case quad2::ADD: p = P[N.a] + P[N.b]; break;
					case quad2::SUB: p = P[N.a] - P[N.b]; break;
					case quad2::NEG: p = -P[N.a]; break;
					case quad2::MUL: p = N.a == N.b ? sqr(P[N.a]) : P[N.a] * P[N.b]; break;
					case quad2::IFUN: p = quad2::eval_unary_interval(N.e, P[N.a]); break;
					default: p = P[N.a].is_empty() ? P[N.a] : quad2::feval(N.op, P[N.a], N.c);
					}
					P[k] = p;
					if (p.is_empty() || p.is_unbounded()) { P[k] = Interval::EMPTY_SET; continue; }     // nodo no definido en x
					const QF& G = E.v[k];
					Interval S(G.c);
					for (size_t q = 0; q < G.lin.size(); q++) S += G.lin[q].second * Z[G.lin[q].first];
					for (size_t q = 0; q < G.Q.size(); q++) {
						const int i = quad2::qi(G.Q[q].first), j = quad2::qj(G.Q[q].first);
						S += G.Q[q].second * (i == j ? sqr(Z[i]) : Z[i] * Z[j]);
					}
					if (control != 1) S += Interval(-G.g, G.g);
					chk1++;
					if (!S.intersects(p)) {
						if (bad_form++ < 5) std::printf("FORMA no contiene f(x): ctr %d nodo %zu op %d forma=[%.17g, %.17g] f=[%.17g, %.17g] g=%.3g\n",
						                                c, k, N.op, S.lb(), S.ub(), p.lb(), p.ub(), G.g);
					}
					if (!E.d[k].intersects(p)) {
						if (bad_d++ < 5) std::printf("INTERVALO del nodo no contiene f(x): ctr %d nodo %zu op %d d=[%.17g, %.17g] f=[%.17g, %.17g]\n",
						                             c, k, N.op, E.d[k].lb(), E.d[k].ub(), p.lb(), p.ub());
					}
				}
				if (row_ok && !P[T.root].is_empty()) {
					Interval rel = Interval(F.c) - center + Interval(L, Uu) + Interval(-err, err);
					for (int i = 0; i < n; i++) if (row[i] != 0) rel += Interval(row[i]) * x[i];
					rows++;
					if (!rel.intersects(P[T.root])) {
						if (bad_row++ < 5) std::printf("FILA no contiene f(x): ctr %d fila=[%.17g, %.17g] f=[%.17g, %.17g] L=%.6g U=%.6g err=%.3g\n",
						                               c, rel.lb(), rel.ub(), P[T.root].lb(), P[T.root].ub(), L, Uu, err);
					}
				}
				// ---------- (II) precision cuadruple, nodos polinomiales sin simbolos de error
				ZQ.assign(n, 0); PQ.assign(nn, 0);
				std::vector<Q128> xq(n);
				for (int i = 0; i < n; i++) {
					const double t = U01(rng);
					const long kz = t < 0.15 ? -(1L << 20) : t < 0.30 ? (1L << 20) : (long) std::floor((2 * U01(rng) - 1) * (1L << 20));
					ZQ[i] = (Q128) kz / (Q128) (1L << 20);
					xq[i] = (Q128) xm[i] + (Q128) xr[i] * ZQ[i];
				}
				for (size_t k = 0; k < nn; k++) {
					if (!poly[k]) continue;
					const Node& N = T.nodes[k];
					switch (N.op) {
					case quad2::V: PQ[k] = xq[N.a]; break;
					case quad2::C: PQ[k] = (Q128) N.c; break;
					case quad2::ADD: PQ[k] = PQ[N.a] + PQ[N.b]; break;
					case quad2::SUB: PQ[k] = PQ[N.a] - PQ[N.b]; break;
					case quad2::NEG: PQ[k] = -PQ[N.a]; break;
					default: PQ[k] = PQ[N.a] * PQ[N.b];
					}
					if (poly[k] != 1) continue;
					const QF& G = E.v[k];
					Q128 Sq = (Q128) G.c, mag = qabs((Q128) G.c) + qabs(PQ[k]);
					for (size_t q = 0; q < G.lin.size(); q++) { const Q128 t = (Q128) G.lin[q].second * ZQ[G.lin[q].first]; Sq += t; mag += qabs(t); }
					for (size_t q = 0; q < G.Q.size(); q++) {
						const Q128 t = (Q128) G.Q[q].second * ZQ[quad2::qi(G.Q[q].first)] * ZQ[quad2::qj(G.Q[q].first)]; Sq += t; mag += qabs(t); }
					const Q128 delta = qabs(PQ[k] - Sq), tol = mag * 8.077935669463161e-28;       // 2^-90
					const Q128 gq = control == 1 ? (Q128) 0 : (Q128) G.g;
					chk2++;
					if (delta > tol) nonzero2++;
					if (delta > gq + tol) {
						if (bad2++ < 5) std::printf("REDONDEO supera g: ctr %d nodo %zu op %d delta=%.6g g=%.6g\n", c, k, N.op, (double) delta, G.g);
					}
					if (G.g > 0) max_ratio = std::max(max_ratio, (double) (delta / (Q128) G.g));
				}
			}
		}
	}
	std::printf("evaluaciones=%ld fallidas=%ld\n", evals, fallidas);
	std::printf("(I)  comprobaciones=%ld forma_mala=%ld intervalo_malo=%ld filas=%ld fila_mala=%ld\n", chk1, bad_form, bad_d, rows, bad_row);
	std::printf("(II) comprobaciones=%ld redondeo_no_nulo=%ld supera_g=%ld max(redondeo/g)=%.4g max(g/magnitud en la raiz)=%.3g\n",
	            chk2, nonzero2, bad2, max_ratio, max_g_rel);
	const long malas = bad_form + bad_d + bad_row + bad2;
	std::printf("%s\n", malas == 0 ? "RESULTADO: sin fallas" : "RESULTADO: CON FALLAS");
	return malas == 0 ? 0 : 1;
}
