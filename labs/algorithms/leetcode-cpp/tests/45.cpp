#include "../submit/45.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().jump(values), expected, label);
    };

    check({2, 3, 1, 1, 4}, 2);
    check({0}, 0);
    check({2, 0, 0}, 1);
    check({1, 2, 0, 1}, 2);
    check({1, 1, 1}, 2);
    check(std::vector<int>(10000, 1), 9999);

    for (int trial = 0; trial < 600; ++trial) {
        auto a = t.numbers(t.number(1, 45), 0, 7);
        int n = static_cast<int>(a.size());
        std::vector<int> hops(n, n);
        hops[0] = 0;
        for (int j = 1; j < n; ++j)
            for (int i = 0; i < j; ++i)
                if (i + a[i] >= j) hops[j] = std::min(hops[j], hops[i] + 1);
        if (hops.back() < n) check(a, hops.back());
    }
    return t.finish();
}
