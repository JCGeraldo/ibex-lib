// Fila que cada aritmetica saca del objetivo de ex8_4_4bis, completo y cuadrado por cuadrado, en la caja inicial y
// en cajas reducidas alrededor del optimo. Toda fila es  f(x) en  c + a^T t + [L, U],  t_i = (x_i - m_i)/r_i en [-1,1].
// Salida (tabuladores): escala  funcion  metodo  c  sum|a|  L  U
//   metodo: af2, sh, exact (Affine2Eval de ibex-affine: c = centro, [L,U] = [-err, err]);
//           q2, q2kn, q2pc, q2full, q2sq, q2pr (quad2: c = F.c, [L,U] = remainder_bound con nvar = n, ensanchado en g);
//           cheb (solo cuadrados sueltos, NO riguroso): cuadrado de Chebyshev aplicado al operando que arma quad2;
//           ref: c = f(centro), L = min y U = max de f - f(centro) por muestreo (cota interior del rango).
#include <bits/stdc++.h>
#include "ibex.h"
#include "ibex_Affine.h"
#include "ibex_KNomial.h"
#include "ibex_ExactMult.h"
#include "ibex_LinearizerQuad2.h"
using namespace std; using namespace ibex;

static const int n = 5;
static void out(double s, const string& fn, const char* m, double c, double sa, double L, double U) {
	printf("%g\t%s\t%s\t%.17g\t%.17g\t%.17g\t%.17g\n", s, fn.c_str(), m, c, sa, L, U);
}

static void affine_rows(double s, const string& fn, Function& f, const IntervalVector& B) {
	static const AffineMode modes[3] = {AFFINE_AF2, AFFINE_SH, AFFINE_EXACT};
	static const char* names[3] = {"af2", "sh", "exact"};
	Affine2Eval ev(f);
	for (int v = 0; v < 3; v++) {
		affine_mode() = modes[v]; knomial_max_k() = 0;
		pair<Domain*, TemplateDomain<AffineMain<AF_fAF2> >*> res = ev.eval(B, AffineVarMainVector<AF_fAF2>(B));
		const AffineMain<AF_fAF2>& af = res.second->i();
		affine_mode() = AFFINE_AF2;
		if (!af.is_active()) { out(s, fn, names[v], NAN, NAN, NAN, NAN); continue; }
		double sa = 0, e = af.err();
		for (int i = 0; i < af.noise_count(); i++) { if (i < n) sa += fabs(af.noise(i)); else e += fabs(af.noise(i)); }
		out(s, fn, names[v], af.mid(), sa, -e, e);
	}
}

static void q2_rows(double s, const string& fn, Function& f, const IntervalVector& B) {
	static const char* names[6] = {"q2", "q2kn", "q2pc", "q2full", "q2sq", "q2pr"};
	quad2::Tape T = quad2::Tape::build(f);
	quad2::Eval E(n); Interval ev;
	E.track_sq = true; E.track_pr = true;       // las listas solo las usan los cierres q2sq y q2pr
	if (!T.supported || !E.eval(T, B, ev)) { for (int k = 0; k < 6; k++) out(s, fn, names[k], NAN, NAN, NAN, NAN); return; }
	const quad2::QF& F = E.result();
	double sa = 0; for (size_t i = 0; i < F.lin.size(); i++) if (F.lin[i].first < n) sa += fabs(F.lin[i].second);
	for (int fb = 0; fb < 6; fb++) {
		double L, U; quad2::remainder_bound(F, n, (quad2::FinalBound) fb, L, U, &E.sqpool, &E.prpool);
		out(s, fn, names[fb], F.c, sa, L - F.g, U + F.g);
	}
}

// cuadrado de Chebyshev sobre el operando G = Cx + Lvar + Lerr + qh de quad2 (|qh| <= rx, cierre termino a termino):
// G^2 = Cx^2 + 2 Cx Lvar + R,  R = 2 Cx (Lerr + qh) + (Lvar + Lerr + qh)^2  en  [-2|Cx| e, 2|Cx| e + (S + e)^2],
// con e = sum|a_err| + rx y S = sum|a_var|. En dobles, sin cubrir el redondeo.
static void cheb_row(double s, const string& fn, Function& g, const IntervalVector& B) {
	quad2::Tape T = quad2::Tape::build(g);
	quad2::Eval E(n); Interval ev;
	if (!T.supported || !E.eval(T, B, ev)) { out(s, fn, "cheb", NAN, NAN, NAN, NAN); return; }
	const quad2::QF& G = E.result();
	double q0 = 0, q1 = 0; if (!G.Q.empty()) quad2::quad_interval(G, q0, q1);
	const double Cx = G.c + 0.5 * (q0 + q1), rx = 0.5 * (q1 - q0);
	double S = 0, e = rx;
	for (size_t i = 0; i < G.lin.size(); i++) { if (G.lin[i].first < n) S += fabs(G.lin[i].second); else e += fabs(G.lin[i].second); }
	out(s, fn, "cheb", Cx * Cx, 2 * fabs(Cx) * S, -2 * fabs(Cx) * e, 2 * fabs(Cx) * e + (S + e) * (S + e));
}

static void ref_row(double s, const string& fn, Function& f, const IntervalVector& B) {
	mt19937_64 rng(7); uniform_real_distribution<double> U01(0, 1);
	Vector p(n); for (int i = 0; i < n; i++) p[i] = B[i].mid();
	const double fc = f.eval(IntervalVector(p)).mid();
	double lo = fc, hi = fc;
	for (int k = 0; k < 20000 + 32; k++) {
		for (int i = 0; i < n; i++) p[i] = k < 32 ? ((k >> i) & 1 ? B[i].ub() : B[i].lb()) : B[i].lb() + B[i].diam() * U01(rng);
		const double v = f.eval(IntervalVector(p)).mid(); lo = min(lo, v); hi = max(hi, v);
	}
	out(s, fn, "ref", fc, 0, lo - fc, hi - fc);
}

int main(int argc, char** argv) {
	System sys(argv[1]);
	const double xs[n] = {0.606036071481, 0.556800826023, 1.13183671749, 0.75, 0.621874486533};   // x* de ibexopt
	const double cst[6] = {0.1570795, 0.314159, 0.4712385, 0.628318, 0.7853975, 0.942477};
	const double ta[6] = {5, 3, 2, 1.5, 1.2, 1.1}, tb[6] = {5, 2, 1, 0.5, 0.2, 0.1};
	vector<string> inner;
	for (int k = 0; k < 6; k++) {
		char a[256], b[256];
		snprintf(a, sizeof a, "x14/exp(x15*ln(%.10g))+x13-%.10g", cst[k], ta[k]);
		snprintf(b, sizeof b, "%.10g-x17/exp(x15*ln(%.10g))+%.10g*x16", tb[k], cst[k], cst[k]);
		inner.push_back(a); inner.push_back(b);
	}
	const double scales[] = {1, 0.3, 0.1, 0.03, 0.01, 0.003};
	for (double s : scales) {
		IntervalVector B(sys.box);
		if (s < 1) for (int i = 0; i < n; i++) B[i] &= Interval(xs[i] - s * sys.box[i].rad(), xs[i] + s * sys.box[i].rad());
		affine_rows(s, "suma", *sys.goal, B); q2_rows(s, "suma", *sys.goal, B); ref_row(s, "suma", *sys.goal, B);
		for (size_t k = 0; k < inner.size(); k++) {
			char nm[16]; snprintf(nm, sizeof nm, "t%02zu", k + 1);
			const string sq = "(" + inner[k] + ")^2";
			Function f("x13", "x14", "x15", "x16", "x17", sq.c_str());
			Function g("x13", "x14", "x15", "x16", "x17", inner[k].c_str());
			affine_rows(s, nm, f, B); q2_rows(s, nm, f, B); cheb_row(s, nm, g, B); ref_row(s, nm, f, B);
		}
	}
	return 0;
}
