#include <climits>
#include "../submit/LCR134.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <cmath>
#include <limits>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](double x, int n) {
        double expected = std::pow(x, n);
        double actual = Solution().myPow(x, n);
        double scale = std::max(1.0, std::abs(expected));
        t.require(std::isfinite(actual) && std::abs(actual - expected) <= 1e-10 * scale,
                  show(x) + "^" + show(n));
    };
    check(2, 10);
    check(2.1, 3);
    check(2, -2);
    check(-2, INT_MIN);
    check(1.0, INT_MIN);
    check(0.5, INT_MAX);
    for (int trial = 0; trial < 700; ++trial) {
        double base = t.number(-50, 50) / 10.0;
        int exponent = t.number(-100, 100);
        if (base == 0.0 && exponent < 0) continue;
        check(base, exponent);
    }

    return t.finish();
}
