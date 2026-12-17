// Prueba del cierre conjunto (Q2_SQ_LIN): (1) sq_lin_J contra el minimo en precision cuadruple; (2) knomial_blocks_bound
// y mixed_blocks_bound con hrow contra muestreo denso de r(z) = z^T H z con z_h = 1, y contra la cota sin hrow.
#include "ibex.h"
#include "ibex_LinearizerQuad2.h"
#include <random>
#include <cstdio>
using namespace ibex; using namespace ibex::quad2;
typedef __float128 Q;
int main(int argc, char** argv) {
	const int N1 = argc > 1 ? atoi(argv[1]) : 200000, N2 = argc > 2 ? atoi(argv[2]) : 20000;
	std::mt19937_64 rng(7); std::uniform_real_distribution<double> U01(0, 1);
	long bad = 0, loose = 0, gain = 0; double worst = 0;
	{ const RoundUp ru;
	for (int it = 0; it < N1; it++) {
		const double sc = std::pow(10.0, 8 * U01(rng) - 4);
		double A = sc * std::pow(10.0, 4 * U01(rng) - 2), U = sc * U01(rng), S = U * 1.5 * U01(rng);
		if (it % 7 == 0) A = 2 * U * (U - S > 0 ? U - S : 0) * (1 + (it % 3 - 1) * 1e-15);   // frontera entre los dos casos
		if (it % 11 == 0) S = 0;
		const double J = sq_lin_J(A, U, S);
		Q h;
		if (!(U > S) || !(A > 0)) h = -(Q) A;
		else { Q t = ((Q) S + (Q) A / (2 * (Q) U)) / (Q) U; if (t > 1) t = 1; const Q d = (Q) U * t - (Q) S; h = -(Q) A * t + (d > 0 ? d * d : 0); }
		if ((Q) (-J) > h) { bad++; if (bad < 5) std::printf("FALLA J: A=%.17g U=%.17g S=%.17g J=%.17g -h=%.17g\n", A, U, S, J, (double) -h); }
		const double rel = (double) (((Q) J + h) / ((Q) A + 1e-300));
		if (rel > 1e-12) loose++; if (rel > worst) worst = rel;
		if (J < A) gain++;
	} }
	std::printf("sq_lin_J: %d casos, %ld fallas, %ld flojos (> 1e-12 A), peor holgura relativa %.3g, con ganancia %ld\n", N1, bad, loose, worst, gain);
	long bad2 = 0, worse = 0, better = 0, tight = 0; double sumgain = 0;
	for (int it = 0; it < N2; it++) {
		const int m = 2 + (int) (rng() % 4), n = m + 1;                     // m simbolos + fila de homogeneizacion
		const int nb = 1 + (int) (rng() % 3);
		std::vector<KNomialBlock> blocks(nb); Vec H(n * n, 0.0);
		for (int b = 0; b < nb; b++) {
			blocks[b].c = (rng() % 4 == 0) ? -1.0 : 1.0; blocks[b].u.assign(n, 0.0);
			const int e = (int) (rng() % m);
			for (int i = 0; i < m; i++) if (rng() % 2 || i == e) blocks[b].u[i] = (2 * U01(rng) - 1) * (i == e ? 6 : 1);
			if (rng() % 5 == 0) blocks[b].u[m] = 2 * U01(rng) - 1;             // a veces con la fila de homogeneizacion
			for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) H[i * n + j] += blocks[b].c * blocks[b].u[i] * blocks[b].u[j];
		}
		for (int i = 0; i < m; i++) { const double a = (rng() % 3 == 0) ? 0 : 40 * (2 * U01(rng) - 1) * U01(rng); H[i * n + m] += 0.5 * a; H[m * n + i] += 0.5 * a; }
		if (rng() % 2) for (int i = 0; i < n; i++) for (int j = i; j < n; j++) { const double e = 0.3 * (2 * U01(rng) - 1); H[i * n + j] += e; if (i != j) H[j * n + i] += e; }
		double L0, U0, L1, U1, L2, U2;
		knomial_blocks_bound(H, n, blocks, L0, U0, -1);
		knomial_blocks_bound(H, n, blocks, L1, U1, m);
		{ const RoundUp ru; std::vector<GivenProd> none; mixed_blocks_bound(H, n, none, 0, blocks, L2, U2, m); }
		if (L1 < L0 || U1 > U0) worse++;
		if (L1 > L0 || U1 < U0) { better++; sumgain += ((L1 - L0) + (U0 - U1)) / (U0 - L0); }
		long double lo = 1e300L, hi = -1e300L;
		std::vector<long double> z(n);
		for (int s = 0; s < 3000; s++) {
			for (int i = 0; i < m; i++) { const int r = rng() % 4; z[i] = r == 0 ? -1 : r == 1 ? 1 : 2 * U01(rng) - 1; }
			z[m] = 1;
			long double v = 0; for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) v += (long double) H[i * n + j] * z[i] * z[j];
			lo = std::min(lo, v); hi = std::max(hi, v);
		}
		const long double tol = 1e-12L * (std::fabs(L0) + std::fabs(U0) + 1);
		if (lo < L1 - tol || hi > U1 + tol || lo < L2 - tol || hi > U2 + tol) { bad2++; if (bad2 < 5) std::printf("FALLA bloque: n=%d L1=%.12g L2=%.12g lo=%.12Lg U1=%.12g hi=%.12Lg\n", n, L1, L2, lo, U1, hi); }
		if (std::fabs(L1 - L2) > 1e-9 * (std::fabs(L1) + 1) || std::fabs(U1 - U2) > 1e-9 * (std::fabs(U1) + 1)) tight++;
	}
	std::printf("bloques: %d matrices, %ld fallas, %ld peores que sin hrow, %ld mejores (ganancia media %.3f del ancho), %ld con knomial != mixed\n", N2, bad2, worse, better, better ? sumgain / better : 0.0, tight);
	return (bad || bad2 || worse) ? 1 : 0;
}
