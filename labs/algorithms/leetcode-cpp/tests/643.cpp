#include "../submit/643.hpp"
#include "../common/check.hpp"
#include <cmath>
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values, int k, double expected) {
        auto input = show(values) + " k=" + show(k);
        double result = Solution().findMaxAverage(values, k);
        if (std::abs(result - expected) > 1e-8 || !std::isfinite(result))
            t.eq(result, expected, input);
        t.require(std::abs(result - expected) <= 1e-8, input);
    };
    check({4, -1, 3, 5, -6}, 3, 7.0 / 3.0);
    check({-8}, 1, -8);
    check({-4, -1, -3}, 2, -2);
    check({1, 2}, 2, 1.5);
    check({2, 3, 1}, 1, 3);
    check({4, 4, 4}, 2, 4);
    check(std::vector<int>(100000, -10000), 100000, -10000);
    check(std::vector<int>(100000, 10000), 50000, 10000);
    for (int trial = 0; trial < 520; ++trial) {
        int n = t.number(1, 36), k = t.number(1, n);
        auto a = t.numbers(n, -100, 100);
        double best = -10001;
        for (int left = 0; left + k <= n; ++left) {
            int sum = 0;
            for (int i = left; i < left + k; ++i)
                sum += a[i];
            best = std::max(best, static_cast<double>(sum) / k);
        }
        check(a, k, best);
    }
    return t.finish();
}
