#include "../submit/287.hpp"
#include "../common/check.hpp"
#include <map>
#include <numeric>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().findDuplicate(values), expected, label);
    };

    check({1, 3, 4, 2, 2}, 2);
    check({1, 1}, 1);
    check({3, 3, 3, 3, 3}, 3);
    check({2, 3, 1, 2}, 2);
    std::vector<int> chain(100001);
    std::iota(chain.begin(), chain.end(), 1);
    chain.back() = 100000;
    check(chain, 100000);
    for (int trial = 0; trial < 550; ++trial) {
        int n = t.number(1, 50), repeat = t.number(1, n), times = t.number(2, n + 1);
        std::vector<int> a(times, repeat);
        for (int v = 1; v <= n && static_cast<int>(a.size()) < n + 1; ++v)
            if (v != repeat) a.push_back(v);
        for (int i = n; i > 0; --i)
            std::swap(a[i], a[t.number(0, i)]);
        std::map<int, int> counts;
        int duplicated = 0;
        for (int value : a)
            if (++counts[value] > 1) duplicated = value;
        auto saved = a;
        t.eq(Solution().findDuplicate(a), duplicated, show(saved));
        t.eq(a, saved, show(saved));
    }
    return t.finish();
}
