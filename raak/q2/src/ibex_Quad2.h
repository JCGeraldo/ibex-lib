//============================================================================
// Formas afines de grado 2 para Ibex (prototipo de integracion, rama raak)
//
//   F = c + a^T z + z^T Q z,   z = (eps de las variables, simbolos de error nuevos) en [-1,1]
//
// Producto: se conserva todo el grado 2; cada parte cuadratica q se separa como q = m + qhat (m = centro de su
// rango) y el resto de grado 3-4 se acota con qhat y pasa a un simbolo de error nuevo. Funciones: Chebyshev
// (pendiente de la secante y residuo analitico en los puntos criticos) para exp, log, sqrt, 1/x, sin, cos, abs,
// x^k, como el modo por omision de ibex-affine; las demas operaciones de Ibex se evaluan por intervalos.
// Como en AffineEval, en cada nodo se lleva un intervalo (operacion por intervalos & rango de la forma) que es el
// dominio de las linealizaciones y la evaluacion 'ev' del linearizador.
//
// Para la relajacion lineal: la parte lineal en las variables se conserva y el resto
// r(z) = sum_{simbolos de error} a_e e + z^T Q z se acota con un encierro final:
//   TT    barato (cada simbolo exacto con su lineal y su diagonal + resto termino a termino)
//   KN    k-nomial (k=3 por omision, variable Q2_KN_K; ibex_KNomial.h, parches 0012-0015)
//   SQ    k-nomial intersectado con el que usa como bloques los cuadrados que vienen de la expresion
//   PR    como SQ, con los productos de la expresion ademas de los cuadrados (cada producto con su rango exacto)
//   PC    bloques producto, pares + soporte completo (m <= 12)   (prodk.h)
//   FULL  bloques producto, pares + triples + completo            (prodk.h)
// y se intersecta con TT.
//
// RIGOR (doc/DISENO_RIGOR.md): cada forma lleva una cota g >= 0 del redondeo acumulado, con el invariante
//   para todo x de la caja existen simbolos de error en [-1,1] con |f(x) - (c + a^T z + z^T Q z)| <= g,
// donde z_i = (x_i - m_i)/r_i para las variables. Los coeficientes se calculan en dobles y su error se acota a
// priori (seccion 3 del diseno) con las sumas de valores absolutos, que se acumulan con redondeo hacia +inf; las
// constantes y las bandas de las funciones se calculan con la aritmetica de intervalos de Ibex. Los cuatro encierros
// finales son rigurosos. No hay margenes heuristicos, salvo en la aproximacion cuadratica de funciones (Q2_UNARY,
// apagada por omision).
//============================================================================
#ifndef __IBEX_QUAD2_H__
#define __IBEX_QUAD2_H__

#include "ibex_Function.h"
#include "ibex_Expr.h"
#include "ibex_KNomial.h"
#include "prodk.h"
#include "ibex_ExactMult.h"
#include "ibex_ExactMultFast.h"
#include <algorithm>
#include <cfenv>
#include <cfloat>
#include <cstdlib>
#include <cmath>
#include <limits>
#include <map>
#include <string>
#include <vector>

namespace ibex {
namespace quad2 {

enum FinalBound { FB_TT = 0, FB_KN = 1, FB_PC = 2, FB_FULL = 3, FB_SQ = 4, FB_PR = 5 };
// Margen heuristico (no riguroso). Solo queda en la aproximacion cuadratica de funciones (Q2_UNARY); el resto del
// calculo usa las cotas de doc/DISENO_RIGOR.md.
static const double QUAD2_MARGIN = 1e-13;
// Cota de un redondeo: |fl(p) - p| <= Q2_EPS |p| + Q2_ETA en cualquier modo de redondeo.
static const double Q2_EPS = DBL_EPSILON;                                   // 2^-52
static const double Q2_ETA = std::numeric_limits<double>::denorm_min();     // 2^-1074
static const double Q2_GAMMA = 8 * DBL_EPSILON;                             // producto: 5 eps demostrado, se usa 8

// Fija el redondeo hacia +inf mientras vive (el modo en que ya corre Ibex con gaol) y restaura el anterior.
struct RoundUp {
	int old;
	RoundUp() : old(std::fegetround()) { if (old != FE_UPWARD) std::fesetround(FE_UPWARD); }
	~RoundUp() { if (old != FE_UPWARD) std::fesetround(old); }
};
// Centro m y radio r con I contenido en [m - r, m + r] como reales (requiere redondeo hacia +inf).
inline void mid_rad(const Interval& I, double& m, double& r) {
	m = I.mid();
	r = std::max(m - I.lb(), I.ub() - m);
}

typedef std::vector<double> Vec;
typedef std::vector<std::pair<int, double> > SV;
typedef std::vector<std::pair<long long, double> > SQ;
inline long long qk(int i, int j) { if (i > j) std::swap(i, j); return ((long long) i << 32) | (unsigned) j; }
inline int qi(long long k) { return (int) (k >> 32); }
inline int qj(long long k) { return (int) (k & 0xffffffff); }

template <class T> inline void merge_into(T& r, const T& x, double sx, const T& y, double sy) {
	r.clear(); r.reserve(x.size() + y.size());
	size_t i = 0, j = 0;
	while (i < x.size() || j < y.size()) {
		if (j == y.size() || (i < x.size() && x[i].first < y[j].first)) { r.push_back(std::make_pair(x[i].first, sx * x[i].second)); i++; }
		else if (i == x.size() || y[j].first < x[i].first) { r.push_back(std::make_pair(y[j].first, sy * y[j].second)); j++; }
		else { r.push_back(std::make_pair(x[i].first, sx * x[i].second + sy * y[j].second)); i++; j++; }
	}
}
template <class T> inline T merge(const T& x, double sx, const T& y, double sy) { T r; merge_into(r, x, sx, y, sy); return r; }

// g: cota del redondeo acumulado (invariante de la cabecera). nl, nq: sumas de |coeficientes| de lin y de Q,
// redondeadas hacia arriba; las fija Eval::eval al terminar cada nodo.
// sq: cuadrados que vinieron de la expresion (solo si Eval::track_sq): pares (b, gamma) que dicen que Q contiene
// gamma (u_b^T z)^2, con u_b = Eval::sqpool[b]. Son pistas para el cierre FB_SQ, no un invariante: el cierre
// recalcula el residuo a partir de Q, asi que su cota vale aunque la pista sea inexacta o ya no este en Q.
// pr: lo mismo para los productos de la expresion (solo si Eval::track_pr): pares (p, gamma) que dicen que Q contiene
// gamma (u_p^T z)(v_p^T z), con (u_p, v_p) = Eval::prpool[p]. Tambien son pistas para el cierre FB_PR.
struct QF { double c; SV lin; SQ Q; bool ok; double g, nl, nq; SV sq, pr; QF() : c(0), ok(true), g(0), nl(0), nq(0) {} };
typedef std::vector<std::pair<SV, SV> > PrPool;

// Todas las funciones de rango suponen redondeo hacia +inf: las cotas superiores se acumulan directamente y las
// inferiores negadas (nlo = -lo).

// rango termino a termino de z^T Q z: lo redondeado hacia abajo, hi hacia arriba
inline void quad_interval(const QF& X, double& lo, double& hi) {
	double nlo = 0; hi = 0;
	for (size_t k = 0; k < X.Q.size(); k++) {
		const double v = X.Q[k].second;
		if (qi(X.Q[k].first) == qj(X.Q[k].first)) { if (v > 0) hi += v; else nlo += -v; }
		else { const double a = std::fabs(v); nlo += a; hi += a; }
	}
	lo = -nlo;
}
inline double lin_abs(const QF& X) { double s = 0; for (size_t k = 0; k < X.lin.size(); k++) s += std::fabs(X.lin[k].second); return s; }
inline double q_abs(const QF& X) { double s = 0; for (size_t k = 0; k < X.Q.size(); k++) s += std::fabs(X.Q[k].second); return s; }

// rango de a z + q z^2 en [-1, 1]: suma a hi una cota superior del maximo y a nlo una de -minimo.
// maximo = a^2 / (4|q|) si q < 0 y |a| < 2|q| (vertice interior), y q + |a| si no; el minimo es simetrico.
// La comparacion es exacta en dobles (2q solo deja de serlo si desborda, y entonces se toma el vertice, que es el
// maximo global de la parabola). El vertice se calcula como (|a|/2) ((|a|/2) / |q|), sin desbordes intermedios.
inline void range_one(double a, double q, double& nlo, double& hi) {
	const double aa = std::fabs(a);
	if (q < 0 && aa < -2 * q) { const double h = 0.5 * aa; hi += h * (h / (-q)); } else hi += q + aa;
	if (q > 0 && aa < 2 * q) { const double h = 0.5 * aa; nlo += h * (h / q); } else nlo += aa - q;
}

// rango (cota) de c + a^T z + z^T Q z: cada simbolo exacto con su lineal y su diagonal, resto termino a termino.
// lin esta ordenada por indice y Q por clave (i, j), asi que las entradas diagonales (i, i) aparecen en orden de i:
// basta un recorrido doble (sin estructuras auxiliares). Redondeado hacia fuera; NO incluye X.g.
inline void qf_range(const QF& X, double& lo, double& hi, bool with_c = true) {
	double nlo = 0, up = 0, off = 0;
	size_t a = 0;                                   // puntero en lin
	for (size_t k = 0; k < X.Q.size(); k++) {
		const int i = qi(X.Q[k].first);
		if (i != qj(X.Q[k].first)) { off += std::fabs(X.Q[k].second); continue; }
		while (a < X.lin.size() && X.lin[a].first < i) { range_one(X.lin[a].second, 0.0, nlo, up); a++; }
		if (a < X.lin.size() && X.lin[a].first == i) { range_one(X.lin[a].second, X.Q[k].second, nlo, up); a++; }
		else range_one(0.0, X.Q[k].second, nlo, up);
	}
	for (; a < X.lin.size(); a++) range_one(X.lin[a].second, 0.0, nlo, up);
	nlo += off; up += off;
	if (with_c) { hi = up + X.c; lo = -(nlo - X.c); } else { hi = up; lo = -nlo; }
}

inline void qf_scale_into(QF& r, const QF& X, double s) {
	r.c = s * X.c;
	r.lin.resize(X.lin.size()); for (size_t k = 0; k < X.lin.size(); k++) r.lin[k] = std::make_pair(X.lin[k].first, s * X.lin[k].second);
	r.Q.resize(X.Q.size()); for (size_t k = 0; k < X.Q.size(); k++) r.Q[k] = std::make_pair(X.Q[k].first, s * X.Q[k].second);
	r.sq.resize(X.sq.size()); for (size_t k = 0; k < X.sq.size(); k++) r.sq[k] = std::make_pair(X.sq[k].first, s * X.sq[k].second);
	r.pr.resize(X.pr.size()); for (size_t k = 0; k < X.pr.size(); k++) r.pr[k] = std::make_pair(X.pr[k].first, s * X.pr[k].second);
}
inline QF qf_scale(const QF& X, double s) { QF r; qf_scale_into(r, X, s); return r; }

// ------------------------------------------------------------------ linealizacion de funciones
struct Lin { double alpha, d1, d2; bool ok; };
inline Lin make_lin(double a, double d1, double d2) { Lin L; L.alpha = a; L.d1 = d1; L.d2 = d2; L.ok = true; return L; }

inline double fval(int op, double x, double k);
enum Op { V, C, CI, ADD, SUB, MUL, SCL, NEG, REC, POW, EXP, LOG, SQRT, SIN, COS, ABS, IFUN };

inline double fval(int op, double x, double k) {
	switch (op) {
	case EXP: return std::exp(x); case LOG: return std::log(x); case SQRT: return std::sqrt(x);
	case REC: return 1 / x; case SIN: return std::sin(x); case COS: return std::cos(x);
	case ABS: return std::fabs(x); default: return std::pow(x, k);
	}
}
// f sobre un intervalo, con la aritmetica de Ibex (rigurosa)
inline Interval feval(int op, const Interval& t, double k) {
	switch (op) {
	case EXP: return exp(t); case LOG: return log(t); case SQRT: return sqrt(t);
	case REC: return 1.0 / t; case SIN: return sin(t); case COS: return cos(t);
	case ABS: return abs(t); default: return pow(t, (int) k);
	}
}

// Banda [d1, d2] de g(t) = f(t) - a t sobre dom: se acumulan evaluaciones por intervalos de g en los extremos y en
// encierros de los puntos criticos.
struct Band {
	int op; double k; Interval A, dom; double d1, d2; bool ok;
	Band(int op, double k, double a, double lo, double hi) : op(op), k(k), A(a), dom(lo, hi), d1(INFINITY), d2(-INFINITY), ok(true) {}
	// t: intervalo que contiene un candidato (extremo o punto critico); solo cuenta su parte dentro del dominio
	void at(const Interval& t) {
		const Interval u = t & dom;
		if (u.is_empty()) return;
		const Interval G = feval(op, u, k) - A * u;
		if (G.is_empty() || G.is_unbounded()) { ok = false; return; }
		d1 = std::min(d1, G.lb()); d2 = std::max(d2, G.ub());
	}
};

// Linealizacion f(t) en a t + [d1, d2] para t en [lo, hi] (lo < hi), rigurosa: la pendiente a es la de la secante
// calculada en dobles (cualquier pendiente es valida) y la banda se obtiene con intervalos. Los extremos de
// g(t) = f(t) - a t estan en lo, en hi o en un punto interior con f'(t) = a (o en 0 para abs); todas las
// soluciones de f'(t) = a se encierran invirtiendo f' con intervalos (doc/DISENO_RIGOR.md, seccion 5).
// La funcion es convexa o concava en todo el dominio (la segunda derivada no cambia de signo), decidido con
// intervalos: solo elige la pendiente, no interviene en la validez de la banda.
inline bool conv_dom(int op, const Interval& dom, double k) {
	switch (op) {
	case EXP: case LOG: case SQRT: return true;
	case REC: return dom.lb() > 0 || dom.ub() < 0;
	case POW: return ((int) k) % 2 == 0 || dom.lb() >= 0 || dom.ub() <= 0;
	case SIN: { const Interval v = sin(dom); return v.lb() >= 0 || v.ub() <= 0; }
	case COS: { const Interval v = cos(dom); return v.lb() >= 0 || v.ub() <= 0; }
	default: return false;
	}
}
inline int q2_slope_mode() { static int v = getenv("Q2_SLOPE") ? std::atoi(getenv("Q2_SLOPE")) : 0; return v; }
inline Lin linearize(int op, double lo, double hi, double k, int slope = -1) {
	Lin bad; bad.ok = false; bad.alpha = bad.d1 = bad.d2 = 0;
	if (op == ABS) {
		if (lo >= 0) return make_lin(1, 0, 0);
		if (hi <= 0) return make_lin(-1, 0, 0);
	}
	if (op == LOG && lo <= 0) return bad;
	if (op == SQRT) { if (hi <= 0) return bad; if (lo < 0) lo = 0; }      // sqrt solo esta definida en t >= 0
	if (op == REC && lo <= 0 && hi >= 0) return bad;
	if (!(lo < hi)) return bad;
	double a = op == REC ? -1 / (lo * hi) : (fval(op, hi, k) - fval(op, lo, k)) / (hi - lo);
	if (!std::isfinite(a)) return bad;
	// Pendiente (experimental, Q2_SLOPE; doc/DISENO_RIGOR.md, 5 y 8.6): la banda de abajo es rigurosa con cualquier
	// pendiente. 0 (por omision) = secante (Chebyshev, banda mas angosta); 1 = derivada en el punto medio;
	// 2 = promedio de las dos. Una derivada no finita deja la secante. Los modos 4 y 5 (ver Eval::eval) usan 1 y 2
	// solo en las funciones cuyo resultado no entra despues en un producto ni en otra funcion, y la secante en el resto.
	if (slope < 0) slope = q2_slope_mode();
	if (slope != 0 && op != ABS) {
		const double m = 0.5 * (lo + hi); double dm = NAN;
		switch (op) {
		case EXP: dm = std::exp(m); break;
		case LOG: dm = 1.0 / m; break;
		case SQRT: dm = 0.5 / std::sqrt(m); break;
		case REC: dm = -1.0 / (m * m); break;
		case SIN: dm = std::cos(m); break;
		case COS: dm = -std::sin(m); break;
		case POW: dm = k * std::pow(m, k - 1); break;
		default: break;
		}
		if (std::isfinite(dm)) a = slope == 1 ? dm : 0.5 * (a + dm);
	}
	Band B(op, k, a, lo, hi);
	B.at(Interval(lo)); B.at(Interval(hi));
	const Interval& A = B.A;
	switch (op) {
	case EXP: if (a > 0) B.at(log(A)); break;                                   // e^t = a
	case LOG: if (a > 0) B.at(1.0 / A); break;                                  // 1/t = a
	case SQRT: if (a > 0) B.at(1.0 / (4.0 * sqr(A))); break;                    // 1/(2 sqrt t) = a
	case REC: if (a < 0) { const Interval t = sqrt(-1.0 / A); B.at(lo > 0 ? t : -t); } break;   // -1/t^2 = a
	case ABS: B.at(Interval(0.0)); break;
	case SIN: case COS: {
		// sin: cos t = a, t = +-acos a + 2 pi n;  cos: -sin t = a, t = asin(-a) + 2 pi n o pi - asin(-a) + 2 pi n
		const double n0 = std::floor((lo - 4 * M_PI) / (2 * M_PI)), n1 = std::ceil((hi + 4 * M_PI) / (2 * M_PI));
		if (n1 - n0 > 400 || std::fabs(lo) > 1e12 || std::fabs(hi) > 1e12) {
			const Interval G = Interval(-1, 1) - A * B.dom;
			if (G.is_unbounded()) return bad;
			return make_lin(a, G.lb(), G.ub());
		}
		const Interval b1 = op == SIN ? acos(A) : asin(-A);
		if (!b1.is_empty()) {
			const Interval b2 = op == SIN ? -b1 : Interval::PI - b1;
			for (double n = n0; n <= n1; n++) { const Interval sft = n * Interval::TWO_PI; B.at(b1 + sft); B.at(b2 + sft); }
		}
		break; }
	case POW: {
		// k t^(k-1) = a: t^e = a/k con e = k - 1
		const int e = (int) k - 1;
		const Interval R = A / k;
		if (e % 2 == 1) B.at(root(R, e));
		else { const Interval Rp = R & Interval::POS_REALS; if (!Rp.is_empty()) { const Interval t = root(Rp, e); B.at(t); B.at(-t); } }
		break; }
	default: return bad;
	}
	if (!B.ok || !(B.d1 <= B.d2)) return bad;
	return make_lin(a, B.d1, B.d2);
}

// ------------------------------------------------------------------ aproximacion cuadratica de funciones
// Modo de las funciones unarias: 0 = lineal (Chebyshev), 1 = cuadratica cuando mejora (variable Q2_UNARY=lin|quad).
inline int q2_unary_mode() {
	// 1 = cuadratica con cota de Taylor rigurosa; 2 = cuadratica con el error medido por muestreo denso (NO rigurosa,
	// solo para medir el techo de la idea)
	static int m = !getenv("Q2_UNARY") ? 0 : std::string(getenv("Q2_UNARY")) == "quad" ? 1
	             : std::string(getenv("Q2_UNARY")) == "quadmuestreo" ? 2 : 0;
	return m;
}
// Cota superior de |f^(3)| en dom (aritmetica de intervalos de Ibex, redondeo hacia fuera). +inf si no aplica.
inline double third_deriv_bound(int op, const Interval& dom, double k) {
	Interval t;
	switch (op) {
	case EXP: t = exp(dom); break;
	case LOG: if (dom.lb() <= 0) return INFINITY; t = 2.0 / pow(dom, 3); break;
	case SQRT: if (dom.lb() <= 0) return INFINITY; t = 0.375 / (pow(dom, 2) * sqrt(dom)); break;
	case REC: if (dom.contains(0)) return INFINITY; t = 6.0 / pow(dom, 4); break;
	case SIN: t = cos(dom); break;                    // f^(3) = -cos
	case COS: t = sin(dom); break;                    // f^(3) = sin
	case POW: { const int kk = (int) k; if (kk < 3) return 0.0; t = Interval((double) kk * (kk - 1) * (kk - 2)) * pow(dom, kk - 3); break; }
	default: return INFINITY;                         // abs (no derivable), otras
	}
	return t.is_empty() ? INFINITY : t.mag();
}

// ------------------------------------------------------------------ cinta desde una ibex::Function
struct Node { int op, a, b; double c, d; const ExprNode* e; };   // d: cota superior (CI); e: nodo de Ibex (IFUN)

struct Tape {
	std::vector<Node> nodes;
	bool supported;
	Tape() : supported(true) {}

	static Tape build(const Function& f) {
		Tape t;
		if (!f.expr().dim.is_scalar()) { t.supported = false; return t; }
		std::map<const ExprNode*, int> id;
		// primer indice de variable de cada argumento (Function::symbol_index es protegido)
		std::vector<int> off(f.nb_arg() + 1, 0);
		for (int i = 0; i < f.nb_arg(); i++) off[i + 1] = off[i] + f.args()[i].dim.size();
		for (int k = f.nodes.size() - 1; k >= 0; k--) {
			const ExprNode& e = f.nodes[k];
			Node n; n.op = -1; n.a = n.b = -1; n.c = n.d = 0; n.e = &e;
			if (const ExprSymbol* s = dynamic_cast<const ExprSymbol*>(&e)) {
				if (!s->dim.is_scalar()) continue;            // vector: se usa via ExprIndex
				n.op = V; n.a = off[s->key];
			} else if (const ExprIndex* ix = dynamic_cast<const ExprIndex*>(&e)) {
				const ExprSymbol* s = dynamic_cast<const ExprSymbol*>(&ix->expr);
				if (!s || !ix->dim.is_scalar() || !s->dim.is_vector()) { t.supported = false; return t; }
				n.op = V; n.a = off[s->key] + ix->index.first_row();
			} else if (const ExprConstant* c = dynamic_cast<const ExprConstant*>(&e)) {
				if (!c->dim.is_scalar()) { t.supported = false; return t; }
				const Interval v = c->get_value();
				if (v.is_degenerated()) { n.op = C; n.c = v.mid(); } else { n.op = CI; n.c = v.lb(); n.d = v.ub(); }
			} else if (const ExprBinaryOp* b = dynamic_cast<const ExprBinaryOp*>(&e)) {
				if (!b->dim.is_scalar()) { t.supported = false; return t; }
				n.a = id.at(&b->left); n.b = id.at(&b->right);
				if (dynamic_cast<const ExprAdd*>(&e)) n.op = ADD;
				else if (dynamic_cast<const ExprSub*>(&e)) n.op = SUB;
				else if (dynamic_cast<const ExprMul*>(&e)) n.op = MUL;
				else if (dynamic_cast<const ExprDiv*>(&e)) {
					Node r; r.op = REC; r.a = n.b; r.b = -1; r.c = r.d = 0; r.e = NULL;
					t.nodes.push_back(r); n.op = MUL; n.b = (int) t.nodes.size() - 1;
				} else { t.supported = false; return t; }      // max, min, atan2: no soportadas
			} else if (const ExprUnaryOp* u = dynamic_cast<const ExprUnaryOp*>(&e)) {
				if (!u->dim.is_scalar()) { t.supported = false; return t; }
				n.a = id.at(&u->expr);
				if (dynamic_cast<const ExprMinus*>(&e)) n.op = NEG;
				else if (dynamic_cast<const ExprSqr*>(&e)) { n.op = MUL; n.b = n.a; }
				else if (const ExprPower* p = dynamic_cast<const ExprPower*>(&e)) {
					if (p->expon == 2) { n.op = MUL; n.b = n.a; }
					else if (p->expon == 1) { id[&e] = n.a; continue; }
					else if (p->expon > 2) { n.op = POW; n.c = p->expon; }
					else n.op = IFUN;
				}
				else if (dynamic_cast<const ExprExp*>(&e)) n.op = EXP;
				else if (dynamic_cast<const ExprLog*>(&e)) n.op = LOG;
				else if (dynamic_cast<const ExprSqrt*>(&e)) n.op = SQRT;
				else if (dynamic_cast<const ExprSin*>(&e)) n.op = SIN;
				else if (dynamic_cast<const ExprCos*>(&e)) n.op = COS;
				else if (dynamic_cast<const ExprAbs*>(&e)) n.op = ABS;
				else n.op = IFUN;                           // tan, atan, cosh, ...: por intervalos
			} else { t.supported = false; return t; }       // vectores, apply, chi
			t.nodes.push_back(n);
			id[&e] = (int) t.nodes.size() - 1;
		}
		t.root = id.at(&f.expr());
		// under_nl[k]: el resultado del nodo k entra (directa o indirectamente) en un producto de dos formas, una potencia
		// o una funcion. Los hijos van antes que los padres en nodes, asi que basta un recorrido hacia atras.
		t.under_nl.assign(t.nodes.size(), 0);
		for (int k = (int) t.nodes.size() - 1; k >= 0; k--) {
			const Node& N = t.nodes[k];
			if (N.op == V || N.op == C || N.op == CI) continue;
			bool lin = N.op == ADD || N.op == SUB || N.op == NEG || N.op == SCL;
			if (N.op == MUL && N.a != N.b && N.a >= 0 && N.b >= 0 && (t.nodes[N.a].op == C || t.nodes[N.b].op == C)) lin = true;
			const char fl = lin ? t.under_nl[k] : 1;
			if (N.a >= 0 && fl) t.under_nl[N.a] = 1;
			if (N.b >= 0 && fl) t.under_nl[N.b] = 1;
		}
		return t;
	}
	int root;
	std::vector<char> under_nl;
};

// evaluacion por intervalos de una operacion unaria de Ibex sobre [lo, hi] (para IFUN)
inline Interval eval_unary_interval(const ExprNode* e, const Interval& x) {
	if (const ExprPower* p = dynamic_cast<const ExprPower*>(e)) return pow(x, p->expon);
	if (dynamic_cast<const ExprTan*>(e)) return tan(x);
	if (dynamic_cast<const ExprAtan*>(e)) return atan(x);
	if (dynamic_cast<const ExprAcos*>(e)) return acos(x);
	if (dynamic_cast<const ExprAsin*>(e)) return asin(x);
	if (dynamic_cast<const ExprCosh*>(e)) return cosh(x);
	if (dynamic_cast<const ExprSinh*>(e)) return sinh(x);
	if (dynamic_cast<const ExprTanh*>(e)) return tanh(x);
	if (dynamic_cast<const ExprAcosh*>(e)) return acosh(x);
	if (dynamic_cast<const ExprAsinh*>(e)) return asinh(x);
	if (dynamic_cast<const ExprAtanh*>(e)) return atanh(x);
	if (dynamic_cast<const ExprSign*>(e)) return sign(x);
	if (dynamic_cast<const ExprFloor*>(e)) return floor(x);
	if (dynamic_cast<const ExprCeil*>(e)) return ceil(x);
	return Interval::all_reals();
}

// ------------------------------------------------------------------ evaluador
// Simbolo antes del cuadrado (doc/DISENO_RIGOR.md, 8.4): activo con los cierres que recuerdan cuadrados, salvo
// que la variable de entorno Q2_SQ_SYM valga 0 (para comparar).
inline bool q2_sq_sym() { static bool v = !(getenv("Q2_SQ_SYM") && std::string(getenv("Q2_SQ_SYM")) == "0"); return v; }
// Q2_SQ_SYM=2 (experimental, 8.5): si ademas el radio rx de la parte cuadratica del operando domina a su parte
// lineal (rx > ||a_x||_1), el operando entero se reduce a la forma afin Cx + Lx + rx z_e antes de elevar al cuadrado
// (como en una forma afin reducida): el termino 2 Cx qhx pasa a ser 2 Cx rx z_e y queda ligado al cuadrado, que el
// cierre conjunto (Q2_SQ_LIN=1) acota junto con el. Q2_SQ_SYM=3: siempre, domine o no.
// Productos (experimental, 8.7; solo con track_pr, es decir q2pr). Q2_PR_SYM: antes de un producto X*Y, un operando
// con parte cuadratica se reduce a la forma afin C + L + r z_e (simbolo nuevo), para que el producto entero
// (Lx + rx z_e)(Ly + ry z_f) quede anotado como un solo bloque: 2 = solo si el radio de la parte cuadratica domina a
// la parte lineal del operando (r > ||a||_1); 3 = siempre; 0 (por omision) = nunca.
// Q2_PR_LIN=1: el cierre acota cada producto anotado junto con los terminos lineales de un simbolo de error propio
// de cada factor (el rango exacto de N de la multiplicacion E), en vez de acotarlos por separado.
// Q2_FLAT=1 (experimental, 8.7): en una funcion, si el intervalo f(dominio) es mas angosto que el resto que dejaria
// la linealizacion (|alfa| por el ancho del resto del operando, mas la banda), se guarda ese intervalo (pendiente 0,
// centro y radio a un simbolo nuevo, como en las funciones evaluadas por intervalos).
inline bool q2_flat() { static bool v = getenv("Q2_FLAT") && std::string(getenv("Q2_FLAT")) == "1"; return v; }
inline int q2_pr_sym_mode() { static int v = getenv("Q2_PR_SYM") ? std::atoi(getenv("Q2_PR_SYM")) : 0; return v; }
inline bool q2_pr_lin() { static bool v = getenv("Q2_PR_LIN") && std::string(getenv("Q2_PR_LIN")) == "1"; return v; }
inline int q2_sq_sym_mode() { static int v = getenv("Q2_SQ_SYM") ? std::atoi(getenv("Q2_SQ_SYM")) : 1; return v; }

struct Eval {
	int nvar, nsym;
	// memoria que se reutiliza entre evaluaciones (sin reservas en el bucle una vez estabilizada la capacidad)
	std::vector<QF> v; std::vector<Interval> d;
	SQ outer, oc, qtmp; SV asym, bsym;
	// cuadrados de la expresion (cierre FB_SQ): si track_sq, cada X*X con dos o mas simbolos en la parte lineal de X
	// deja en sqpool[b] esa parte lineal (el a de a a^T que entra en Q) y (b, 1) en la lista sq del resultado.
	// Las listas se propagan como la parte cuadratica: suma, escala y producto por el centro del otro factor.
	bool track_sq; std::vector<SV> sqpool; int nsq;
	// productos de la expresion (cierre FB_PR): si track_pr, cada X*Y con X distinto de Y y tres o mas simbolos entre
	// las dos partes lineales deja en prpool[p] el par (parte lineal de X, parte lineal de Y) y (p, 1) en la lista
	// pr del resultado. Con uno y un simbolo el producto es un solo termino z_i z_j, que el cierre ya acota exacto.
	bool track_pr; PrPool prpool; int npr;
	explicit Eval(int nvar) : nvar(nvar), nsym(nvar), track_sq(false), nsq(0), track_pr(false), npr(0) {}
	void add_err(QF& F, double e) { if (e > 0) F.lin.push_back(std::make_pair(nsym++, e)); }

	// r = X * Y (r no debe ser X ni Y). magx, magy: cotas de |f_x|, |f_y| en la caja (intervalos de los nodos).
	// Requiere X.nl, X.nq, Y.nl, Y.nq y redondeo hacia +inf. Deja r.c, r.lin, r.Q y r.g (doc/DISENO_RIGOR.md, 4):
	//   X = Cx + Lx + qhx con Cx un doble, qhx = z^T Qx z - (Cx - X.c) y |qhx| <= rx (lo mismo para Y);
	//   X Y = [Cx Cy - Cy (Cx - X.c) - Cx (Cy - Y.c)] + (Cy ax + Cx ay)^T z + z^T (Cy Qx + Cx Qy + ax ay^T) z + T,
	//   T = Lx qhy + Ly qhx + qhx qhy va a un simbolo de error nuevo.
	// La constante se calcula con intervalos; el redondeo de los coeficientes se acota con Q2_GAMMA W.
	void mul_into(QF& r, const QF& X, const QF& Y, bool same, double magx, double magy) {
		double Cx = X.c, Cy = Y.c, rx = 0, ry = 0;
		if (!X.Q.empty()) {
			double q0, q1; quad_interval(X, q0, q1);
			Cx = X.c + 0.5 * (q0 + q1);
			rx = std::max((q1 - Cx) + X.c, (Cx - X.c) - q0);      // >= max(q1 - (Cx - X.c), (Cx - X.c) - q0)
		}
		if (same) { Cy = Cx; ry = rx; }
		else if (!Y.Q.empty()) {
			double q0, q1; quad_interval(Y, q0, q1);
			Cy = Y.c + 0.5 * (q0 + q1);
			ry = std::max((q1 - Cy) + Y.c, (Cy - Y.c) - q0);
		}
		const bool symsq0 = same && track_sq && rx > 0 && q2_sq_sym();
		const bool symred = symsq0 && (q2_sq_sym_mode() == 3 || (q2_sq_sym_mode() == 2 && rx > X.nl));
		// Reduccion de un operando con parte cuadratica antes de un producto (8.7): qhx = rx z_e con un simbolo nuevo
		const int pm = (!same && track_pr) ? q2_pr_sym_mode() : 0;
		const bool redx = pm >= 2 && rx > 0 && (pm == 3 || rx > X.nl);
		const bool redy = pm >= 2 && ry > 0 && (pm == 3 || ry > Y.nl);
		if (redx) { asym = X.lin; asym.push_back(std::make_pair(nsym++, rx)); }
		if (redy) { bsym = Y.lin; bsym.push_back(std::make_pair(nsym++, ry)); }
		static const SQ noq; static const SV nosv;
		if (symred) { asym = X.lin; asym.push_back(std::make_pair(nsym++, rx)); merge_into(r.lin, asym, Cx, asym, Cx); qtmp.clear(); }
		else { merge_into(r.lin, redx ? asym : X.lin, Cy, redy ? bsym : Y.lin, Cx); merge_into(qtmp, redx ? noq : X.Q, Cy, redy ? noq : Y.Q, Cx); }
		// Cuadrado de un operando con parte cuadratica, cuando se recuerdan los cuadrados (8.4): como |qhx| <= rx,
		// qhx = rx z_e para algun z_e en [-1,1]; con ese simbolo nuevo (Lx + qhx)^2 = (Lx + rx z_e)^2 es un cuadrado
		// exacto en los simbolos, entra completo en Q y no deja resto T.
		const bool symsq = symsq0;
		const SV* ax = &X.lin; const SV* ay = &Y.lin;
		if (symred) ax = ay = &asym;
		else if (symsq) { asym = X.lin; asym.push_back(std::make_pair(nsym++, rx)); ax = ay = &asym; }
		if (redx) ax = &asym;
		if (redy) ay = &bsym;
		outer.clear();
		for (size_t i = 0; i < ax->size(); i++) for (size_t j = 0; j < ay->size(); j++)
			outer.push_back(std::make_pair(qk((*ax)[i].first, (*ay)[j].first), (*ax)[i].second * (*ay)[j].second));
		std::sort(outer.begin(), outer.end());
		oc.clear();
		for (size_t k = 0; k < outer.size(); k++) {
			if (!oc.empty() && oc.back().first == outer[k].first) oc.back().second += outer[k].second; else oc.push_back(outer[k]);
		}
		merge_into(r.Q, qtmp, 1.0, oc, 1.0);
		if (track_sq) {
			if (symred) r.sq.clear(); else merge_into(r.sq, redx ? nosv : X.sq, Cy, redy ? nosv : Y.sq, Cx);
			if (same && ax->size() >= 2) {
				if ((size_t) nsq == sqpool.size()) sqpool.push_back(SV());
				sqpool[nsq] = *ax;
				r.sq.push_back(std::make_pair(nsq++, 1.0));       // nsq es mayor que todo indice anterior: sigue ordenada
			}
		} else r.sq.clear();
		if (track_pr) {
			if (symred) r.pr.clear(); else merge_into(r.pr, redx ? nosv : X.pr, Cy, redy ? nosv : Y.pr, Cx);
			if (!same && !ax->empty() && !ay->empty() && ax->size() + ay->size() >= 3) {
				if ((size_t) npr == prpool.size()) prpool.push_back(std::make_pair(SV(), SV()));
				prpool[npr].first = *ax; prpool[npr].second = *ay;
				r.pr.push_back(std::make_pair(npr++, 1.0));
			}
		} else r.pr.clear();
		// resto T en [-tneg, tpos]: centro kap (cualquier doble) y radio rho hacia arriba
		const double sa = (symsq || redx) ? X.nl + rx : X.nl, sb = symsq ? sa : (redy ? Y.nl + ry : Y.nl);    // normas de los factores de a a^T
		const double rxe = redx ? 0 : rx, rye = redy ? 0 : ry;                 // lo que queda sin simbolo propio
		double tneg, tpos;
		if (symsq) { tneg = tpos = 0; }
		else if (same) { tneg = 2 * sa * rx; tpos = tneg + rx * rx; }
		else { tneg = tpos = sa * rye + sb * rxe + rxe * rye; }
		const double kap = 0.5 * (tpos - tneg);
		const double rho = std::max(tpos - kap, kap + tneg);
		// constante exacta Cx Cy - Cy (Cx - X.c) - Cx (Cy - Y.c) + kap, con intervalos
		const Interval ICx(Cx), ICy(Cy);
		Interval K = ICx * ICy;
		if (!symred) {
			if (!X.Q.empty() && !redx) K -= ICy * (ICx - Interval(X.c));
			if (!Y.Q.empty() && !redy) K -= ICx * (ICy - Interval(Y.c));
		}
		K += Interval(kap);
		double gc; mid_rad(K, r.c, gc);
		// redondeo de los coeficientes y propagacion de las cotas de entrada
		const double W = std::fabs(Cy) * (sa + X.nq) + std::fabs(Cx) * (sb + Y.nq) + sa * sb;
		r.g = X.g * magy + Y.g * (magx + X.g) + gc + Q2_GAMMA * W + Q2_ETA * (8.0 * (double) (r.lin.size() + r.Q.size()));
		add_err(r, rho);
	}

	// Evaluacion de la cinta en la caja. Como AffineEval de ibex-affine, en cada nodo se lleva tambien un intervalo
	// d = (operacion por intervalos sobre los intervalos de los hijos) & (rango de la forma ensanchado en su cota de
	// redondeo g): ese intervalo es el dominio de las linealizaciones de funciones y su valor en la raiz es la
	// evaluacion 'ev' que usa el linearizador. Devuelve false si la evaluacion no es posible en esta caja (dominio,
	// valores no finitos, interseccion vacia).
	// El resultado queda en result() (sin copia); out recibe una copia si se pide. La cota de redondeo del
	// resultado es result().g.
	// Aproximacion cuadratica f(X) ~ f(m) + alpha (X-m) + gamma (X-m)^2 +- delta, interpolando f en los tres nodos
	// de Chebyshev de dom = [m-rr, m+rr] (m y m +- s, s = rr sqrt(3)/2). Cota del error de interpolacion:
	// |f - p| <= max|f^(3)| rr^3 / 24  (max |(x-m)((x-m)^2 - s^2)| = rr^3/4 en el dominio). (X-m)^2 se calcula con
	// mul_into (grado 2 conservado, resto de grado 3-4 a un simbolo). Se usa solo si delta + |gamma| (resto de
	// (X-m)^2) < dlin (error de la linealizacion de Chebyshev); si no, devuelve false y se usa la lineal.
	// NO es rigurosa (interpola con valores en dobles); apagada por omision.
	QF ybuf, ysq, ay, gs;
	bool unary_quad(QF& r, const QF& x, const Node& N, const Interval& dom, double dlin) {
		const double m = dom.mid(), rr = dom.rad();
		if (!(rr > 0) || !std::isfinite(m)) return false;
		const double sn = rr * 0.8660254037844386;
		const double f0 = fval(N.op, m, N.c), fp = fval(N.op, m + sn, N.c), fm = fval(N.op, m - sn, N.c);
		if (!(std::isfinite(f0) && std::isfinite(fp) && std::isfinite(fm))) return false;
		const double alpha = (fp - fm) / (2 * sn), gamma = (fp + fm - 2 * f0) / (2 * sn * sn);
		double dint;
		if (q2_unary_mode() == 2) {          // muestreo denso del residuo (no riguroso)
			dint = 0;
			for (int i = 0; i <= 2000; i++) {
				const double t = dom.lb() + dom.diam() * i / 2000.0, y = t - m;
				const double fv = fval(N.op, t, N.c);
				if (!std::isfinite(fv)) return false;
				dint = std::max(dint, std::fabs(fv - (f0 + alpha * y + gamma * y * y)));
			}
			dint *= 1.01;
		} else {
			const double M3 = third_deriv_bound(N.op, dom, N.c);
			if (!std::isfinite(M3)) return false;
			dint = M3 * rr * rr * rr / 24.0;
		}
		if (!(dint < dlin)) return false;
		ybuf.c = x.c - m; ybuf.lin = x.lin; ybuf.Q = x.Q; ybuf.g = x.g; ybuf.nl = x.nl; ybuf.nq = x.nq;
		const int nsym0 = nsym;
		mul_into(ysq, ybuf, ybuf, true, rr, rr);
		ysq.nl = lin_abs(ysq); ysq.nq = q_abs(ysq);
		const double eS = (nsym > nsym0) ? ysq.lin.back().second : 0.0;   // error de truncar (X-m)^2
		const double dtot = dint + std::fabs(gamma) * eS;
		if (!(dtot < dlin)) { nsym = nsym0; return false; }
		qf_scale_into(ay, ybuf, alpha);
		qf_scale_into(gs, ysq, gamma);
		r.c = f0 + ay.c + gs.c;
		merge_into(r.lin, ay.lin, 1.0, gs.lin, 1.0);
		merge_into(r.Q, ay.Q, 1.0, gs.Q, 1.0);
		r.g = std::fabs(alpha) * x.g + std::fabs(gamma) * ysq.g
		    + QUAD2_MARGIN * (std::fabs(f0) + std::fabs(alpha) * (std::fabs(ybuf.c) + x.nl + x.nq) + std::fabs(gamma) * (rr * rr + ysq.nl + ysq.nq));
		add_err(r, dint);
		quad_unary_count()++;
		return true;
	}
	static long& quad_unary_count() { static long c = 0; return c; }

	const QF& result() const { return v[root_]; }
	bool eval(const Tape& T, const IntervalVector& box, QF& out, Interval& ev) {
		if (!eval(T, box, ev)) return false;
		out = v[root_];
		return true;
	}
	bool eval(const Tape& T, const IntervalVector& box, Interval& ev) {
		const RoundUp round_up;
		nsym = nvar; nsq = 0; npr = 0;
		const size_t nn = T.nodes.size();
		if (v.size() < nn) { v.resize(nn); d.resize(nn); }
		for (size_t k = 0; k < nn; k++) {
			const Node& N = T.nodes[k];
			QF& r = v[k];
			r.c = 0; r.g = 0; r.lin.clear(); r.Q.clear(); r.sq.clear(); r.pr.clear();
			Interval di;
			// redondeo de los coeficientes que falta sumar a r.g cuando se conozcan las normas del resultado:
			// 0 nada (exacto, o ya incluido); 1 suma (eps por |c| + normas); 2 escala (eps por normas + eta por coeficiente)
			int post = 0;
			switch (N.op) {
			case V: {
				double rd; mid_rad(box[N.a], r.c, rd);
				if (!(std::isfinite(r.c) && std::isfinite(rd))) return false;
				if (rd > 0) r.lin.push_back(std::make_pair(N.a, rd));
				di = box[N.a];
				break; }
			case C: r.c = N.c; di = Interval(N.c); break;
			case CI: { di = Interval(N.c, N.d); double rd; mid_rad(di, r.c, rd); add_err(r, rd); break; }
			case ADD: case SUB: {
				const double sg = N.op == ADD ? 1 : -1;
				r.c = v[N.a].c + sg * v[N.b].c; merge_into(r.lin, v[N.a].lin, 1.0, v[N.b].lin, sg); merge_into(r.Q, v[N.a].Q, 1.0, v[N.b].Q, sg);
				if (track_sq) merge_into(r.sq, v[N.a].sq, 1.0, v[N.b].sq, sg);
				if (track_pr) merge_into(r.pr, v[N.a].pr, 1.0, v[N.b].pr, sg);
				r.g = v[N.a].g + v[N.b].g; post = 1;
				di = N.op == ADD ? d[N.a] + d[N.b] : d[N.a] - d[N.b];
				break; }
			case NEG: qf_scale_into(r, v[N.a], -1.0); r.g = v[N.a].g; di = -d[N.a]; break;
			case MUL:
				mul_into(r, v[N.a], v[N.b], N.a == N.b, d[N.a].mag(), d[N.b].mag());
				di = N.a == N.b ? sqr(d[N.a]) : d[N.a] * d[N.b];
				break;
			default: {
				const QF& x = v[N.a];
				const Interval& dx = d[N.a];
				const double l = dx.lb(), h = dx.ub();
				if (!(std::isfinite(l) && std::isfinite(h))) return false;
				switch (N.op) {
				case REC: di = 1.0 / dx; break;
				case POW: di = pow(dx, (int) N.c); break;
				case EXP: di = exp(dx); break;
				case LOG: di = log(dx); break;
				case SQRT: di = sqrt(dx); break;
				case SIN: di = sin(dx); break;
				case COS: di = cos(dx); break;
				case ABS: di = abs(dx); break;
				default: di = eval_unary_interval(N.e, dx);
				}
				if (di.is_empty() || di.is_unbounded()) return false;
				if (N.op == IFUN) {
					// por intervalos: centro y radio a un simbolo nuevo (di contiene f(f_x(x)): no hereda g)
					double rd; mid_rad(di, r.c, rd); add_err(r, rd);
				} else if (h - l <= 1e-15 * std::max(1.0, std::fabs(l))) {
					// dominio casi puntual: constante, con el radio de f(dx) como redondeo
					mid_rad(di, r.c, r.g);
				} else {
					int sm = q2_slope_mode();
					// 4, 5: pendiente 1 o 2 solo si el resultado no entra despues en un producto ni en otra funcion;
					// 6, 7: ademas, solo si la funcion es convexa o concava en el dominio (conv_dom)
					if (sm >= 6) sm = ((k < T.under_nl.size() && T.under_nl[k]) || !conv_dom(N.op, dx, N.c)) ? 0 : sm - 5;
					else if (sm >= 4) sm = (k < T.under_nl.size() && T.under_nl[k]) ? 0 : sm - 3;
					const Lin L = linearize(N.op, l, h, N.c, sm);
					if (!L.ok) return false;
					// banda [d1, d2]: centro kap a la constante, radio rho (hacia arriba) a un simbolo nuevo
					const double kap = 0.5 * (L.d1 + L.d2);
					const double rho = std::max(L.d2 - kap, kap - L.d1);
					bool done = false;
					if (q2_unary_mode() >= 1 && N.op != ABS) done = unary_quad(r, x, N, dx, rho);
					if (!done && q2_flat()) {
						// ancho del resto de x: simbolos de error y parte cuadratica (termino a termino), hacia arriba
						double wx = 0;
						for (size_t q = 0; q < x.lin.size(); q++) if (x.lin[q].first >= nvar) wx += 2 * std::fabs(x.lin[q].second);
						if (!x.Q.empty()) { double q0, q1; quad_interval(x, q0, q1); wx += q1 - q0; }
						if (di.diam() < std::fabs(L.alpha) * wx + (L.d2 - L.d1)) {
							double rd; mid_rad(di, r.c, rd); add_err(r, rd);     // di contiene f(f_x(x)): no hereda g
							done = true;
						}
					}
					if (!done) {
						qf_scale_into(r, x, L.alpha);
						const Interval K = Interval(L.alpha) * Interval(x.c) + Interval(kap);
						double gc; mid_rad(K, r.c, gc);
						r.g = std::fabs(L.alpha) * x.g + gc; post = 2;
						// Una banda del tamano del redondeo de su propia evaluacion (dominio muy estrecho) no merece un
						// simbolo, que agrandaria los productos posteriores: su radio se suma a g, que acota lo mismo.
						if (rho <= 32 * Q2_EPS * (di.mag() + std::fabs(L.alpha) * dx.mag())) r.g += rho;
						else add_err(r, rho);
					}
				}
			} }
			// normas del resultado (hacia arriba) y redondeo pendiente
			double nl = 0, nq = 0;
			for (size_t q = 0; q < r.lin.size(); q++) nl += std::fabs(r.lin[q].second);
			for (size_t q = 0; q < r.Q.size(); q++) nq += std::fabs(r.Q[q].second);
			r.nl = nl; r.nq = nq;
			if (post == 1) r.g += Q2_EPS * (std::fabs(r.c) + nl + nq);
			else if (post == 2) r.g += Q2_EPS * (nl + nq) + Q2_ETA * (double) (r.lin.size() + r.Q.size());
			if (!(std::isfinite(r.c) && std::isfinite(nl + nq + r.g))) return false;
			double fl, fh; qf_range(r, fl, fh);
			if (!(std::isfinite(fl) && std::isfinite(fh))) return false;
			// rango de la forma ensanchado en g: (-fl) + g hacia arriba y negado; fh + g hacia arriba
			di &= Interval(-((-fl) + r.g), fh + r.g);
			if (di.is_empty()) return false;
			d[k] = di;
		}
		root_ = T.root;
		ev = d[T.root];
		return true;
	}
private:
	int root_ = 0;
};

// ------------------------------------------------------------------ encierro final del resto
// homogeneizada de c? no: de r(z) = lin^T z + z^T Q z  (sin constante); devuelve el tamano m+1
inline int homog(const SV& lin, const SQ& Q, Vec& H, std::vector<int>* ids_out = NULL) {
	static thread_local std::vector<int> ids;
	ids.clear();
	for (size_t k = 0; k < lin.size(); k++) ids.push_back(lin[k].first);
	for (size_t k = 0; k < Q.size(); k++) { ids.push_back(qi(Q[k].first)); ids.push_back(qj(Q[k].first)); }
	std::sort(ids.begin(), ids.end()); ids.erase(std::unique(ids.begin(), ids.end()), ids.end());
	const int m = (int) ids.size(), s = m + 1;
	auto ix = [&](int id) { return (int) (std::lower_bound(ids.begin(), ids.end(), id) - ids.begin()); };
	H.assign(s * s, 0.0);
	for (size_t k = 0; k < Q.size(); k++) {
		const int a = ix(qi(Q[k].first)), b = ix(qj(Q[k].first));
		if (a == b) H[a * s + a] += Q[k].second; else { H[a * s + b] += 0.5 * Q[k].second; H[b * s + a] += 0.5 * Q[k].second; }
	}
	for (size_t k = 0; k < lin.size(); k++) { const int a = ix(lin[k].first); H[a * s + m] += 0.5 * lin[k].second; H[m * s + a] += 0.5 * lin[k].second; }
	if (ids_out) *ids_out = ids;
	return s;
}

// k-nomial: cota [L, U] de z^T H z en [-1,1]^n (como bound_full del driver de medicion, redondeo hacia +inf)
// k del k-nomial de q2kn: por omision 3 (en las mediciones en la raiz k >= 4 casi no cambia la cota y la busqueda
// de cliques crece mucho); se puede cambiar con la variable de entorno Q2_KN_K.
inline int q2_kn_k() { static int k = getenv("Q2_KN_K") ? std::atoi(getenv("Q2_KN_K")) : 3; return k; }

// Cierre conjunto de un cuadrado con el termino lineal de su simbolo dominante (doc/DISENO_RIGOR.md, 8.5; apagado
// por omision, Q2_SQ_LIN=1 lo activa). En la homogeneizada, la fila hrow vale 1 y la entrada (e, hrow) del residuo
// es la mitad del coeficiente lineal alfa de z_e. Si en un bloque (u^T z)^2 el simbolo e domina, U = |u_e| > S =
// sum_{i != e} |u_i|, entonces para todo z de la caja
//     alfa z_e + (u^T z)^2  >=  min_{t en [0,1]} -|alfa| t + max(0, U t - S)^2  >  -|alfa|,
// mientras que por separado se obtiene -|alfa| + 0 (es la ganancia de la multiplicacion E en los cuadrados de
// formas con error dominante). El termino lineal de cada simbolo se une a lo mas a un bloque por lado.
inline bool q2_sq_lin() { static bool v = getenv("Q2_SQ_LIN") && std::string(getenv("Q2_SQ_LIN")) == "1"; return v; }

// Devuelve J con -J <= min_{t en [0,1]} -A' t + max(0, U t - S')^2 para todo 0 <= A' <= A y 0 <= S' <= S (el minimo
// decrece con A y con S); J <= A. Supone redondeo hacia +inf y A, U, S >= 0.
inline double sq_lin_J(double A, double U, double S) {
	if (!(U > S) || !(A > 0) || !std::isfinite(A) || !std::isfinite(U)) return A;
	double J = A;
	// minimo sin la restriccion t <= 1 (vertice de la parabola): -(A S / U + (A / 2U)^2)
	const double h = A / (2.0 * U);
	const double J1 = (A * S) / U + h * h;
	if (J1 < J) J = J1;
	// si la derivada en t = 1 es <= 0, es decir A >= 2 U (U - S), el minimo esta en t = 1: -A + (U - S)^2
	const double dup = U - S;                                   // >= U - S
	if (A >= 2.0 * U * dup) {
		const double dlo = -(S - U);                              // <= U - S
		if (dlo > 0) { const double d2lo = -((-dlo) * dlo); const double J2 = A - d2lo; if (J2 < J) J = J2; }
	}
	return J;
}

// Simbolo dominante de un bloque (distinto de hrow): devuelve su fila, o -1 si ninguno domina; U = |u_e| y
// S >= sum_{i != e} |u_i|. Supone redondeo hacia +inf.
inline int sq_dominant(const std::vector<double>& u, int n, int hrow, double& U, double& S) {
	int e = -1; double best = 0;
	for (int i = 0; i < n; i++) if (std::fabs(u[i]) > best) { best = std::fabs(u[i]); e = i; }
	if (e < 0 || e == hrow) return -1;
	double s = 0; for (int i = 0; i < n; i++) if (i != e) s += std::fabs(u[i]);
	if (!(best > s)) return -1;
	U = best; S = s; return e;
}

// Cota rigurosa [L, U] de z^T H0 z en [-1,1]^n con bloques c_b (u_b^T z)^2 cualesquiera, c_b = +-1: cada bloque
// en c_b [0, (sum |u_b,i|)^2] y el residuo H0 - sum c_b u_b u_b^T entrada por entrada, todo hacia +inf.
// Con hrow >= 0 (fila de homogeneizacion, que vale 1) aplica ademas el cierre conjunto de sq_lin_J.
inline void knomial_blocks_bound(const Vec& H0, int n, const std::vector<KNomialBlock>& blocks, double& L, double& U, int hrow = -1) {
	const int old = std::fegetround(); std::fesetround(FE_UPWARD);
	double u = 0, negl = 0;
	for (size_t b = 0; b < blocks.size(); b++) {
		double s = 0; for (int i = 0; i < n; i++) s += std::fabs(blocks[b].u[i]);
		if (blocks[b].c > 0) u += s * s; else negl += s * s;
	}
	for (int i = 0; i < n; i++) for (int j = i; j < n; j++) {
		const double q = 0.5 * (H0[i * n + j] + H0[j * n + i]);
		double tu = 0, nt = 0;
		for (size_t b = 0; b < blocks.size(); b++) if (blocks[b].u[i] != 0 && blocks[b].u[j] != 0) {
			const double si = blocks[b].c * blocks[b].u[i]; tu += si * blocks[b].u[j]; nt += (-si) * blocks[b].u[j]; }
		const double rup = q + nt, rlo = -(tu - q);
		if (i == j) { if (rup > 0) u += rup; if (rlo < 0) negl += -rlo; }
		else { const double m2 = 2.0 * std::max(std::fabs(rlo), std::fabs(rup)); u += m2; negl += m2; }
	}
	if (q2_sq_lin() && hrow >= 0 && hrow < n && !blocks.empty()) {
		static thread_local Vec cl, cu;
		cl.assign(n, 0.0); cu.assign(n, 0.0);
		for (size_t b = 0; b < blocks.size(); b++) {
			double Ub, Sb; const int e = sq_dominant(blocks[b].u, n, hrow, Ub, Sb);
			if (e < 0) continue;
			const int i = std::min(e, hrow), j = std::max(e, hrow);        // la misma entrada del bucle de arriba
			const double q = 0.5 * (H0[i * n + j] + H0[j * n + i]);
			double tu = 0, nt = 0;
			for (size_t c = 0; c < blocks.size(); c++) if (blocks[c].u[i] != 0 && blocks[c].u[j] != 0) {
				const double si = blocks[c].c * blocks[c].u[i]; tu += si * blocks[c].u[j]; nt += (-si) * blocks[c].u[j]; }
			const double rup = q + nt, rlo = -(tu - q);
			const double A = 2.0 * std::max(std::fabs(rlo), std::fabs(rup));
			const double cred = -(sq_lin_J(A, Ub, Sb) - A);                // <= A - J
			if (blocks[b].c > 0) { if (cred > cl[e]) cl[e] = cred; } else { if (cred > cu[e]) cu[e] = cred; }
		}
		for (int e = 0; e < n; e++) { if (cl[e] > 0) negl = negl - cl[e]; if (cu[e] > 0) u = u - cu[e]; }
	}
	std::fesetround(old);
	L = -negl; U = u;
}

inline void knomial_interval(const Vec& H0, int n, int k, double& L, double& U, int hrow = -1) {
	static thread_local Vec Q, w;
	static thread_local std::vector<KNomialBlock> blocks;
	Q = H0; w.assign(n, 2.0); blocks.clear();
	knomial_rewrite(Q, w, n, k, blocks);
	knomial_blocks_bound(H0, n, blocks, L, U, hrow);
}

// Como knomial_interval, con los cuadrados de la expresion como bloques dados: sq son los pares (b, gamma) de la
// forma, pool[b] el vector u_b por simbolo e ids el simbolo de cada fila de H0 (de homog; la ultima fila es la de
// homogeneizacion y no entra en estos bloques). Se restan de H0 (en dobles), la busqueda k-nomial sigue sobre lo
// que queda y la cota se calcula con todos los bloques, dados y encontrados. Un bloque con un simbolo que ya no
// esta en H0, o con coeficientes no finitos, se descarta. Devuelve el numero de bloques dados que se usaron.
// Cuadrados dados: convierte los pares (b, gamma) de la forma en bloques sign(gamma) (sqrt|gamma| u_b^T z)^2 sobre
// las filas de H0 (ids: simbolo de cada fila). Devuelve cuantos quedaron en given[0..).
inline size_t given_squares(int n, const std::vector<int>& ids, const SV& sq, const std::vector<SV>& pool,
                            std::vector<KNomialBlock>& given) {
	size_t ng = 0;
	for (size_t t = 0; t < sq.size(); t++) {
		const double gam = sq[t].second;
		if (gam == 0 || !std::isfinite(gam) || sq[t].first < 0 || (size_t) sq[t].first >= pool.size()) continue;
		if (ng == given.size()) given.push_back(KNomialBlock());
		KNomialBlock& B = given[ng];
		B.c = gam > 0 ? 1.0 : -1.0; B.u.assign(n, 0.0);
		const double f = std::sqrt(std::fabs(gam));
		const SV& u = pool[sq[t].first];
		bool ok = true;
		for (size_t q = 0; q < u.size() && ok; q++) {
			const int pos = (int) (std::lower_bound(ids.begin(), ids.end(), u[q].first) - ids.begin());
			if (pos >= (int) ids.size() || ids[pos] != u[q].first) { ok = false; break; }
			B.u[pos] = f * u[q].second;
			ok = std::isfinite(B.u[pos]);
		}
		if (ok) ng++;
	}
	return ng;
}

inline int knomial_interval_sq(const Vec& H0, int n, int k, const std::vector<int>& ids, const SV& sq,
                               const std::vector<SV>& pool, double& L, double& U, int hrow = -1) {
	static thread_local Vec Q, w;
	static thread_local std::vector<KNomialBlock> blocks, given;
	const size_t ng = given_squares(n, ids, sq, pool, given);
	if (ng == 0) { knomial_interval(H0, n, k, L, U, hrow); return 0; }
	Q = H0; w.assign(n, 2.0); blocks.clear();
	for (size_t b = 0; b < ng; b++) {
		const KNomialBlock& B = given[b];
		for (int i = 0; i < n; i++) if (B.u[i] != 0) { const double ci = B.c * B.u[i]; for (int j = 0; j < n; j++) if (B.u[j] != 0) Q[i * n + j] -= ci * B.u[j]; }
	}
	knomial_rewrite(Q, w, n, k, blocks);
	for (size_t b = 0; b < ng; b++) blocks.push_back(given[b]);
	knomial_blocks_bound(H0, n, blocks, L, U, hrow);
	return (int) ng;
}

// bloques producto: cota rigurosa [L, U] de z^T H z en [-1,1]^m (H simetrica) a partir de bloques (u_p, v_p)
// cualesquiera, con  z^T H z = sum_p (u_p^T z)(v_p^T z) + z^T R z,  R = H - sum_p (u_p v_p^T + v_p u_p^T)/2
// (doc/DISENO_RIGOR.md, seccion 8.1). Supone redondeo hacia +inf.
//   - R se encierra entrada por entrada: Ru >= R y Rn >= -R, acumuladas hacia arriba (esquema de knomial_interval).
//   - El rango de cada bloque es el de x*y sobre el zonotopo plano de generadores (u_i, v_i): recorrido del borde
//     con intervalos (shifted_product_range, parche 0016) sobre los generadores en orden angular exacto (predicado
//     de ibex_ExactMultFast.h: filtro en dobles y producto cruz en __float128 si el signo es dudoso).
// Un bloque con coeficientes no finitos se descarta (queda en el residuo).
inline void product_blocks_bound(const Vec& H, int m, const std::vector<prodk::Block>& blocks, double& L, double& U) {
	static thread_local Vec Ru, Rn;
	static thread_local std::vector<exact_mult_detail::Gen> gens;
	Ru = H; Rn.resize(H.size());
	for (size_t i = 0; i < H.size(); i++) Rn[i] = -H[i];
	double u = 0, negl = 0;
	for (size_t b = 0; b < blocks.size(); b++) {
		const prodk::Block& B = blocks[b];
		bool finite = true;
		for (int i = 0; i < B.s; i++) finite = finite && std::isfinite(B.u[i]) && std::isfinite(B.v[i]);
		if (!finite) continue;
		gens.clear();
		for (int i = 0; i < B.s; i++) {
			double gu = B.u[i], gv = B.v[i];
			if (gu == 0.0 && gv == 0.0) continue;
			if (gu < 0.0 || (gu == 0.0 && gv < 0.0)) { gu = -gu; gv = -gv; }      // cambio de signo exacto
			exact_mult_detail::Gen g; g.u = gu; g.v = gv; gens.push_back(g);
		}
		std::sort(gens.begin(), gens.end(), [](const exact_mult_detail::Gen& x, const exact_mult_detail::Gen& y) {
			exact_mult_fast::Gen a, c; a.u = x.u; a.v = x.v; c.u = y.u; c.v = y.v;
			return exact_mult_fast::angle_less(a, c); });
		const Interval sh = exact_mult_detail::shifted_product_range(gens, Interval(0.0), Interval(0.0));
		u += sh.ub(); negl += -sh.lb();
		for (int i = 0; i < B.s; i++) for (int j = i; j < B.s; j++) {
			const double tu = 0.5 * (B.u[i] * B.v[j] + B.v[i] * B.u[j]);               // >= t = (u_i v_j + v_i u_j)/2
			const double tn = 0.5 * ((-B.u[i]) * B.v[j] + (-B.v[i]) * B.u[j]);         // >= -t
			const int k = B.S[i] * m + B.S[j];
			Ru[k] += tn; Rn[k] += tu;
		}
	}
	for (int i = 0; i < m; i++) for (int j = i; j < m; j++) {
		const double rup = Ru[i * m + j], nrlo = Rn[i * m + j];                      // R_ij en [-nrlo, rup]
		if (i == j) { if (rup > 0) u += rup; if (nrlo > 0) negl += nrlo; }
		else { const double m2 = 2.0 * std::max(std::fabs(rup), std::fabs(nrlo)); u += m2; negl += m2; }
	}
	L = -negl; U = u;
}

// Productos de la expresion (FB_PR). Un bloque dado es (u^T z)(v^T z) con u, v dispersos sobre las filas de H0
// (S: filas del soporte, crecientes). max_pr limita cuantos se usan (los de mayor |gamma| ||u||_1 ||v||_1).
struct GivenProd { std::vector<int> S; std::vector<double> u, v; double w; };
inline int q2_pr_max() { static int k = getenv("Q2_PR_MAX") ? std::atoi(getenv("Q2_PR_MAX")) : 64; return k; }

// Cota rigurosa [L, U] de z^T H0 z en [-1,1]^n (H0 simetrica) con
//   z^T H0 z = sum_p (u_p^T z)(v_p^T z) + sum_b c_b (u_b^T z)^2 + z^T R z,
// para productos y cuadrados cualesquiera: cada producto con el rango de x*y sobre su zonotopo plano (como en
// product_blocks_bound), cada cuadrado en c_b [0, (sum|u_b,i|)^2] y R entrada por entrada, con R encerrada entre
// cotas acumuladas hacia +inf (Ru >= R, Rn >= -R). Supone redondeo hacia +inf.
inline void mixed_blocks_bound(const Vec& H0, int n, const std::vector<GivenProd>& prods, size_t np,
                               const std::vector<KNomialBlock>& sqs, double& L, double& U, int hrow = -1) {
	static thread_local Vec Ru, Rn;
	static thread_local std::vector<exact_mult_detail::Gen> gens;
	Ru = H0; Rn.resize(H0.size());
	for (size_t i = 0; i < H0.size(); i++) Rn[i] = -H0[i];
	double u = 0, negl = 0;
	for (size_t p = 0; p < np; p++) {
		const GivenProd& B = prods[p];
		const int s = (int) B.S.size();
		// Cierre conjunto (Q2_PR_LIN, 8.7): je, jf = posiciones en el bloque de un simbolo propio de cada factor (esta en
		// u y no en v, o al reves) con termino lineal en el residuo (entrada (fila, hrow) no nula); el de mayor |alfa|.
		int je = -1, jf = -1;
		if (hrow >= 0 && hrow < n && q2_pr_lin()) {
			double be = 0, bf = 0;
			for (int i = 0; i < s; i++) {
				if (B.S[i] == hrow) continue;
				const int k = B.S[i] * n + hrow;
				const double A = std::max(std::fabs(Ru[k]), std::fabs(Rn[k]));
				if (!(A > 0)) continue;
				if (B.u[i] != 0 && B.v[i] == 0) { if (A > be) { be = A; je = i; } }
				else if (B.v[i] != 0 && B.u[i] == 0) { if (A > bf) { bf = A; jf = i; } }
			}
			if (je < 0 || jf < 0) je = jf = -1;                  // con un solo factor con error no hay ganancia (E = SH)
		}
		gens.clear();
		for (int i = 0; i < s; i++) {
			if (i == je || i == jf) continue;
			double gu = B.u[i], gv = B.v[i];
			if (gu == 0.0 && gv == 0.0) continue;
			if (gu < 0.0 || (gu == 0.0 && gv < 0.0)) { gu = -gu; gv = -gv; }
			exact_mult_detail::Gen g; g.u = gu; g.v = gv; gens.push_back(g);
		}
		std::sort(gens.begin(), gens.end(), [](const exact_mult_detail::Gen& x, const exact_mult_detail::Gen& y) {
			exact_mult_fast::Gen a, c; a.u = x.u; a.v = x.v; c.u = y.u; c.v = y.v;
			return exact_mult_fast::angle_less(a, c); });
		bool joint = false;
		if (je >= 0) {
			// g(z) = (ub^T z + u_e z_e)(vb^T z + v_f z_f) + alfa z_e + beta z_f es afin en z_e y en z_f: sus extremos estan
			// en las esquinas (s1, s2) de {-1,1}^2, donde vale el producto desplazado (ub^T z + s1 u_e)(vb^T z + s2 v_f)
			// mas s1 alfa + s2 beta. Por la simetria z -> -z, las esquinas (s1, s2) y (-s1, -s2) tienen el mismo rango del
			// producto: bastan dos recorridos. alfa y beta se encierran con el residuo: R_eh en [-Rn, Ru], alfa = 2 R_eh.
			const int ke = B.S[je] * n + hrow, kf = B.S[jf] * n + hrow;
			const Interval IA(-2.0 * Rn[ke], 2.0 * Ru[ke]), IB(-2.0 * Rn[kf], 2.0 * Ru[kf]);
			const Interval PP = exact_mult_detail::shifted_product_range(gens, Interval(B.u[je]), Interval(B.v[jf]));
			const Interval PM = exact_mult_detail::shifted_product_range(gens, Interval(B.u[je]), Interval(-B.v[jf]));
			const Interval S1 = IA + IB, D1 = IA - IB;
			Interval J = PP + S1; J |= PP - S1; J |= PM + D1; J |= PM - D1;
			if (!J.is_empty() && !J.is_unbounded()) {
				u += J.ub(); negl += -J.lb();
				Ru[ke] = 0; Rn[ke] = 0; Ru[kf] = 0; Rn[kf] = 0;      // esos dos terminos lineales ya estan acotados en J
				joint = true;
			} else {                                             // sin cota conjunta: se reponen los dos generadores
				for (int t = 0; t < 2; t++) { const int i = t == 0 ? je : jf; double gu = B.u[i], gv = B.v[i];
					if (gu < 0.0 || (gu == 0.0 && gv < 0.0)) { gu = -gu; gv = -gv; }
					exact_mult_detail::Gen g; g.u = gu; g.v = gv; gens.push_back(g); }
				std::sort(gens.begin(), gens.end(), [](const exact_mult_detail::Gen& x, const exact_mult_detail::Gen& y) {
					exact_mult_fast::Gen a, c; a.u = x.u; a.v = x.v; c.u = y.u; c.v = y.v;
					return exact_mult_fast::angle_less(a, c); });
			}
		}
		if (!joint) {
			const Interval sh = exact_mult_detail::shifted_product_range(gens, Interval(0.0), Interval(0.0));
			u += sh.ub(); negl += -sh.lb();
		}
		for (int i = 0; i < s; i++) for (int j = i; j < s; j++) {
			const double tu = 0.5 * (B.u[i] * B.v[j] + B.v[i] * B.u[j]);
			const double tn = 0.5 * ((-B.u[i]) * B.v[j] + (-B.v[i]) * B.u[j]);
			const int k = B.S[i] * n + B.S[j];
			Ru[k] += tn; Rn[k] += tu;
		}
	}
	for (size_t b = 0; b < sqs.size(); b++) {
		const KNomialBlock& B = sqs[b];
		double s1 = 0; for (int i = 0; i < n; i++) s1 += std::fabs(B.u[i]);
		if (B.c > 0) u += s1 * s1; else negl += s1 * s1;
		for (int i = 0; i < n; i++) if (B.u[i] != 0) {
			const double si = B.c * B.u[i];
			for (int j = i; j < n; j++) if (B.u[j] != 0) { Ru[i * n + j] += (-si) * B.u[j]; Rn[i * n + j] += si * B.u[j]; }
		}
	}
	for (int i = 0; i < n; i++) for (int j = i; j < n; j++) {
		const double rup = Ru[i * n + j], nrlo = Rn[i * n + j];
		if (i == j) { if (rup > 0) u += rup; if (nrlo > 0) negl += nrlo; }
		else { const double m2 = 2.0 * std::max(std::fabs(rup), std::fabs(nrlo)); u += m2; negl += m2; }
	}
	if (q2_sq_lin() && hrow >= 0 && hrow < n && !sqs.empty()) {        // cierre conjunto de sq_lin_J
		static thread_local Vec cl, cu;
		cl.assign(n, 0.0); cu.assign(n, 0.0);
		for (size_t b = 0; b < sqs.size(); b++) {
			double Ub, Sb; const int e = sq_dominant(sqs[b].u, n, hrow, Ub, Sb);
			if (e < 0) continue;
			const int k = std::min(e, hrow) * n + std::max(e, hrow);
			const double A = 2.0 * std::max(std::fabs(Ru[k]), std::fabs(Rn[k]));
			const double cred = -(sq_lin_J(A, Ub, Sb) - A);
			if (sqs[b].c > 0) { if (cred > cl[e]) cl[e] = cred; } else { if (cred > cu[e]) cu[e] = cred; }
		}
		for (int e = 0; e < n; e++) { if (cl[e] > 0) negl = negl - cl[e]; if (cu[e] > 0) u = u - cu[e]; }
	}
	L = -negl; U = u;
}

// Cierre con los productos y los cuadrados de la expresion como bloques dados: se restan de H0 (en dobles), la
// busqueda k-nomial sigue sobre lo que queda y la cota es mixed_blocks_bound con todos. Un bloque con un simbolo
// que ya no esta en H0 o con coeficientes no finitos se descarta. Devuelve cuantos bloques dados se usaron.
inline int blocks_interval_pr(const Vec& H0, int n, int k, const std::vector<int>& ids, const SV& sq, const std::vector<SV>& sqpool,
                              const SV& pr, const PrPool& prpool, double& L, double& U, int hrow = -1) {
	static thread_local Vec Q, w;
	static thread_local std::vector<KNomialBlock> blocks, given;
	static thread_local std::vector<GivenProd> prods;
	const size_t ng = given_squares(n, ids, sq, sqpool, given);
	size_t np = 0;
	for (size_t t = 0; t < pr.size(); t++) {
		const double gam = pr[t].second;
		if (gam == 0 || !std::isfinite(gam) || pr[t].first < 0 || (size_t) pr[t].first >= prpool.size()) continue;
		if (np == prods.size()) prods.push_back(GivenProd());
		GivenProd& B = prods[np];
		const SV& a = prpool[pr[t].first].first; const SV& b = prpool[pr[t].first].second;
		B.S.clear(); B.u.clear(); B.v.clear();
		bool ok = true; double su = 0, sv = 0;
		size_t i = 0, j = 0;                                        // union ordenada de los soportes (ids es creciente)
		while ((i < a.size() || j < b.size()) && ok) {
			const int sym = (j == b.size() || (i < a.size() && a[i].first <= b[j].first)) ? a[i].first : b[j].first;
			const int pos = (int) (std::lower_bound(ids.begin(), ids.end(), sym) - ids.begin());
			if (pos >= (int) ids.size() || ids[pos] != sym) { ok = false; break; }
			double cu = 0, cv = 0;
			if (i < a.size() && a[i].first == sym) { cu = gam * a[i].second; i++; }
			if (j < b.size() && b[j].first == sym) { cv = b[j].second; j++; }
			ok = std::isfinite(cu) && std::isfinite(cv);
			B.S.push_back(pos); B.u.push_back(cu); B.v.push_back(cv); su += std::fabs(cu); sv += std::fabs(cv);
		}
		if (!ok) continue;
		B.w = su * sv;
		np++;
	}
	if (ng == 0 && np == 0) return 0;
	const size_t cap = (size_t) std::max(0, q2_pr_max());
	if (np > cap) {                                                 // los de mayor peso primero
		std::partial_sort(prods.begin(), prods.begin() + cap, prods.begin() + np, [](const GivenProd& x, const GivenProd& y) { return x.w > y.w; });
		np = cap;
	}
	Q = H0; w.assign(n, 2.0); blocks.clear();
	for (size_t b = 0; b < ng; b++) {
		const KNomialBlock& B = given[b];
		for (int i = 0; i < n; i++) if (B.u[i] != 0) { const double ci = B.c * B.u[i]; for (int j = 0; j < n; j++) if (B.u[j] != 0) Q[i * n + j] -= ci * B.u[j]; }
	}
	for (size_t p = 0; p < np; p++) {
		const GivenProd& B = prods[p];
		for (size_t i = 0; i < B.S.size(); i++) for (size_t j = 0; j < B.S.size(); j++)
			Q[B.S[i] * n + B.S[j]] -= 0.5 * (B.u[i] * B.v[j] + B.v[i] * B.u[j]);
	}
	knomial_rewrite(Q, w, n, k, blocks);
	for (size_t b = 0; b < ng; b++) blocks.push_back(given[b]);
	mixed_blocks_bound(H0, n, prods, np, blocks, L, U, hrow);
	return (int) (ng + np);
}

// cota [L, U] del resto r(z) = sum_{simbolos e >= nvar} a_e z_e + z^T Q z (la parte lineal en las variables queda
// fuera; tampoco incluye F.g). Rigurosa con los cuatro cierres: el rango termino a termino va redondeado hacia
// fuera; knomial_interval (FB_KN) y product_blocks_bound (FB_PC, FB_FULL) recalculan el residuo a partir de H y de
// los bloques con redondeo hacia +inf, para bloques cualesquiera. La busqueda de bloques de prodk.h sigue en dobles.
inline void remainder_bound(const QF& F, int nvar, FinalBound fb, double& L, double& U, const std::vector<SV>* sqpool = NULL,
                            const PrPool* prpool = NULL) {
	static thread_local QF R; static thread_local Vec H; static thread_local std::vector<int> ids;
	static thread_local std::vector<prodk::Block> blocks;
	const RoundUp round_up;
	R.c = 0; R.Q = F.Q; R.lin.clear();
	for (size_t k = 0; k < F.lin.size(); k++) if (F.lin[k].first >= nvar) R.lin.push_back(F.lin[k]);
	qf_range(R, L, U, false);
	if (fb == FB_TT || R.Q.empty()) return;
	const int s = homog(R.lin, R.Q, H, (fb == FB_SQ || fb == FB_PR) ? &ids : NULL);
	double l2, u2;
	const int hr = (q2_sq_lin() || q2_pr_lin()) ? s - 1 : -1;         // fila de homogeneizacion para los cierres conjuntos
	if (fb == FB_KN) knomial_interval(H, s, q2_kn_k(), l2, u2, hr);
	else if (fb == FB_SQ) {
		// k-nomial como FB_KN, intersectado con el que parte de los cuadrados de la expresion (si hay)
		knomial_interval(H, s, q2_kn_k(), l2, u2, hr);
		if (sqpool && !F.sq.empty()) {
			double l3, u3;
			if (knomial_interval_sq(H, s, q2_kn_k(), ids, F.sq, *sqpool, l3, u3, hr) > 0) { l2 = std::max(l2, l3); u2 = std::min(u2, u3); }
		}
	} else if (fb == FB_PR) {
		// k-nomial como FB_KN, intersectado con el de FB_SQ (solo los cuadrados dados, la busqueda sigue sobre los
		// productos) y con el que parte de los productos y los cuadrados de la expresion: nunca peor que FB_KN ni FB_SQ
		knomial_interval(H, s, q2_kn_k(), l2, u2, hr);
		double l3, u3;
		if (sqpool && !F.sq.empty() && knomial_interval_sq(H, s, q2_kn_k(), ids, F.sq, *sqpool, l3, u3, hr) > 0) { l2 = std::max(l2, l3); u2 = std::min(u2, u3); }
		if (sqpool && prpool && !F.pr.empty() && blocks_interval_pr(H, s, q2_kn_k(), ids, F.sq, *sqpool, F.pr, *prpool, l3, u3, hr) > 0) { l2 = std::max(l2, l3); u2 = std::min(u2, u3); }
	} else {
		prodk::prodk_interval(H, s, true, fb == FB_FULL ? 40 : 0, 12, &blocks);
		product_blocks_bound(H, s, blocks, l2, u2);
	}
	// las mitades de homog son exactas salvo en subnormales: a lo mas eta por entrada
	const double slack = Q2_ETA * ((double) s * (double) s);
	l2 = -((-l2) + slack); u2 = u2 + slack;
	L = std::max(L, l2); U = std::min(U, u2);
}

} // namespace quad2
} // namespace ibex

#endif
