#include "../submit/55.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, bool expected) {
        const auto label = show(values);
        t.eq(Solution().canJump(values), expected, label);
    };

    check({2, 0, 1, 0, 4}, false);
    check({0}, true);
    check({1, 0}, true);
    check({0, 2}, false);
    check({2, 0, 2, 0, 1}, true);
    check(std::vector<int>(10000, 1), true);

    for (int trial = 0; trial < 600; ++trial) {
        auto a = t.numbers(t.number(1, 45), 0, 7);
        int n = static_cast<int>(a.size());
        std::vector<int> hops(n, n);
        hops[0] = 0;
        for (int j = 1; j < n; ++j)
            for (int i = 0; i < j; ++i)
                if (i + a[i] >= j) hops[j] = std::min(hops[j], hops[i] + 1);
        check(a, hops.back() < n);
    }
    return t.finish();
}
