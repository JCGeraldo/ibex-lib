#include <bits/stdc++.h>
#include "ibex.h"
#include "ibex_ExactMult.h"
#include "ibex_ExactMultFast.h"
using namespace std; using namespace ibex;
int main() {
	mt19937_64 rng(5); normal_distribution<double> N(0, 1); uniform_int_distribution<int> NI(1, 12);
	for (int k = 0; k < 200000; k++) {
		const int n = NI(rng); vector<double> a(n), b(n);
		for (int i = 0; i < n; i++) { a[i] = N(rng); b[i] = N(rng); if (k % 7 == 0 && i > 0) { a[i] = a[0] * (1 + 1e-15 * i); b[i] = b[0]; } }
		const double x0 = 2 * N(rng), y0 = 2 * N(rng), sc = (k % 3 == 0) ? 0.0 : (k % 3 == 1 ? 1e-9 : 1.0), ex = fabs(N(rng)) * sc, ey = fabs(N(rng)) * sc;
		for (int e = 0; e < 2; e++) { const Interval I = exact_mult_fast::raf_mult_enclosure_fast(a.data(), b.data(), n, x0, ex, y0, ey, e == 1); printf("%.17g %.17g\n", I.lb(), I.ub()); }
	}
	return 0;
}
