#include "../submit/LCR188.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().bestTiming(values), expected, label);
    };

    check({}, 0);
    check({9}, 0);
    check({8, 2, 5, 1, 6}, 5);
    check({6, 4, 3, 1}, 0);
    check({0, 10000}, 10000);
    check({0, 0}, 0);
    check({5, 8, 1}, 3);
    std::vector<int> large(100000, 9000);
    large.front() = 3;
    check(large, 8997);
    for (int trial = 0; trial < 480; ++trial) {
        auto a = t.numbers(t.number(0, 60), 0, 10000);
        int best = 0;
        for (std::size_t i = 0; i < a.size(); ++i)
            for (std::size_t j = i + 1; j < a.size(); ++j)
                best = std::max(best, a[j] - a[i]);
        check(a, best);
    }
    return t.finish();
}
