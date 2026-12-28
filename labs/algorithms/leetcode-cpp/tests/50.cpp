#include "../submit/50.hpp"
#include "../common/check.hpp"
#include <cmath>
#include <limits>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](double x, int exponent) {
        auto expected = std::pow(static_cast<long double>(x), exponent);
        t.require(std::isfinite(expected) && std::abs(expected) <= 1.0e4L, "test bounds");
        double actual = Solution().myPow(x, exponent);
        t.require(std::isfinite(actual) && std::abs(actual - expected) <=
                                               1e-8L * std::max(1.0L, std::abs(expected)),
                  show(x) + " ^ " + show(exponent) + " expected=" + show(expected) +
                      " actual=" + show(actual));
    };
    check(2, -5);
    check(0, 3);
    check(3, 0);
    check(2, 13);
    check(-2, 3);
    check(-2, -4);
    check(1, std::numeric_limits<int>::min());
    check(-1, std::numeric_limits<int>::min());
    check(-1, std::numeric_limits<int>::max());
    check(0.5, 90);
    for (int offset = -9; offset <= 9; ++offset) {
        double x = 1.0 + offset * 0.0000000004;
        check(x, std::numeric_limits<int>::min());
        check(-x, std::numeric_limits<int>::max());
    }

    for (int trial = 0; trial < 450; ++trial) {
        int n = t.number(100000, 2147483647);
        if (trial % 2 != 0) n = -n;
        double x = 1.0 + t.number(-800, 800) / (100.0 * n);
        check(x, n);
        check(-x, n);
    }
    for (int trial = 0; trial < 800; ++trial) {
        double x = t.number(-50, 50) / 10.0;
        int n = t.number(-16, 16);
        if (x == 0 && n <= 0) continue;
        if (std::abs(std::pow(static_cast<long double>(x), n)) <= 1.0e4L) check(x, n);
    }
    return t.finish();
}
