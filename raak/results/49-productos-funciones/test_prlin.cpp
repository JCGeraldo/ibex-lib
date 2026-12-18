// Prueba del cierre conjunto de productos (Q2_PR_LIN=1): mixed_blocks_bound con hrow contra (1) muestreo de
// r(z) = z^T H z con z_h = 1 (rejilla en los simbolos compartidos, esquinas en los propios) y (2) la cota sin hrow.
// Correr con Q2_PR_LIN=1 (y sin la variable como control: las dos cotas deben coincidir).
#include "ibex.h"
#include "ibex_LinearizerQuad2.h"
#include <random>
#include <cstdio>
using namespace ibex; using namespace ibex::quad2;
int main(int argc, char** argv) {
	const int N = argc > 1 ? atoi(argv[1]) : 20000;
	std::mt19937_64 rng(11); std::uniform_real_distribution<double> U01(0, 1);
	long bad = 0, worse = 0, better = 0, same = 0; double sumgain = 0, maxslack = 0, sumslack = 0; long nslack = 0;
	for (int it = 0; it < N; it++) {
		const int ms = 1 + (int) (rng() % 3);                 // simbolos compartidos
		const int np = 1 + (int) (rng() % 2);                 // productos
		const int m = ms + 2 * np + (int) (rng() % 2), n = m + 1;   // + dos propios por producto (+ uno suelto)
		Vec H(n * n, 0.0); std::vector<GivenProd> prods(np);
		for (int p = 0; p < np; p++) {
			GivenProd& B = prods[p]; B.S.clear(); B.u.clear(); B.v.clear();
			for (int i = 0; i < ms; i++) { B.S.push_back(i); B.u.push_back((rng() % 4 == 0) ? 0 : 2 * U01(rng) - 1); B.v.push_back((rng() % 4 == 0) ? 0 : 2 * U01(rng) - 1); }
			const int e = ms + 2 * p, f = e + 1;
			const double se = (rng() % 5 == 0) ? 0 : (2 * U01(rng) - 1) * 2, sf = (rng() % 5 == 0) ? 0 : (2 * U01(rng) - 1) * 2;
			B.S.push_back(e); B.u.push_back(se); B.v.push_back(0);
			B.S.push_back(f); B.u.push_back(0); B.v.push_back(sf);
			for (size_t i = 0; i < B.S.size(); i++) for (size_t j = 0; j < B.S.size(); j++) H[B.S[i] * n + B.S[j]] += 0.5 * (B.u[i] * B.v[j] + B.v[i] * B.u[j]);
			const double a = (rng() % 4 == 0) ? 0 : 6 * (2 * U01(rng) - 1), b = (rng() % 4 == 0) ? 0 : 6 * (2 * U01(rng) - 1);
			H[e * n + m] += 0.5 * a; H[m * n + e] += 0.5 * a; H[f * n + m] += 0.5 * b; H[m * n + f] += 0.5 * b;
		}
		if (rng() % 3 == 0) for (int i = 0; i < n; i++) for (int j = i; j < n; j++) { const double e = 0.05 * (2 * U01(rng) - 1); H[i * n + j] += e; if (i != j) H[j * n + i] += e; }
		const bool noise = false;
		std::vector<KNomialBlock> nosq; double L0, U0, L1, U1;
		{ const RoundUp ru; mixed_blocks_bound(H, n, prods, np, nosq, L0, U0, -1); mixed_blocks_bound(H, n, prods, np, nosq, L1, U1, m); }
		const double tol = 1e-12 * (std::fabs(L0) + std::fabs(U0) + 1);
		if (L1 < L0 - tol || U1 > U0 + tol) worse++;
		if (L1 > L0 + tol || U1 < U0 - tol) { better++; sumgain += ((L1 - L0) + (U0 - U1)) / (U0 - L0); } else same++;
		long double lo = 1e300L, hi = -1e300L; std::vector<long double> z(n); z[m] = 1;
		const int G = ms == 1 ? 201 : ms == 2 ? 41 : 15; long tot = 1; for (int i = 0; i < ms; i++) tot *= G;
		const int npriv = m - ms;
		for (long g = 0; g < tot; g++) {
			long t = g; for (int i = 0; i < ms; i++) { z[i] = -1 + 2.0L * (t % G) / (G - 1); t /= G; }
			for (int c = 0; c < (1 << npriv); c++) {
				for (int i = 0; i < npriv; i++) z[ms + i] = (c >> i) & 1 ? 1 : -1;
				long double v = 0; for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) v += (long double) H[i * n + j] * z[i] * z[j];
				lo = std::min(lo, v); hi = std::max(hi, v);
			}
		}
		if (lo < L1 - tol || hi > U1 + tol) { bad++; if (bad < 5) std::printf("FALLA: n=%d L1=%.12g lo=%.12Lg U1=%.12g hi=%.12Lg\n", n, L1, lo, U1, hi); }
		if (np == 1 && m == ms + 2) { const double sl = (double) (((lo - L1) + (U1 - hi)) / (hi - lo + 1e-300L)); sumslack += sl; nslack++; if (sl > maxslack) maxslack = sl; }
		(void) noise;
	}
	std::printf("%d matrices: %ld fallas de contencion, %ld peores que sin el cierre conjunto, %ld mejores (ganancia media %.3f del ancho), %ld iguales\n", N, bad, worse, better, better ? sumgain / better : 0.0, same);
	std::printf("holgura frente al rango muestreado con un solo producto y sin residuo extra (%ld casos): media %.4f, maxima %.4f del ancho\n", nslack, nslack ? sumslack / nslack : 0.0, maxslack);
	return (bad || worse) ? 1 : 0;
}
