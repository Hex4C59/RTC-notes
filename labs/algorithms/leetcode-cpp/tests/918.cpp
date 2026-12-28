#include "../submit/918.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().maxSubarraySumCircular(values), expected, label);
    };

    check({6, -7, 4, 2}, 12);
    check({-4}, -4);
    check({-5, -2, -8}, -2);
    check({-3, 0, -2}, 0);
    check({1, 2, 3}, 6);
    check({0}, 0);
    check({4, -2, 7, -9}, 9);
    check(std::vector<int>(30000, 30000), 900000000);
    check(std::vector<int>(30000, -30000), -30000);
    for (int trial = 0; trial < 560; ++trial) {
        int n = t.number(1, 20);
        auto a = t.numbers(n, -50, 50);
        int best = a[0];
        for (int start = 0; start < n; ++start) {
            int sum = 0;
            for (int len = 1; len <= n; ++len) {
                sum += a[(start + len - 1) % n];
                best = std::max(best, sum);
            }
        }
        check(a, best);
    }
    return t.finish();
}
