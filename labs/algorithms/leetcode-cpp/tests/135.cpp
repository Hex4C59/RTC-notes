#include "../submit/135.hpp"
#include "../common/check.hpp"
#include <numeric>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().candy(values), expected, label);
    };

    check({1, 2, 4, 3, 2, 2}, 10);
    check({0}, 1);
    check({3, 3}, 2);
    check({1, 2, 3, 2}, 7);
    check({3, 2, 1}, 6);
    std::vector<int> rising(50000);
    std::iota(rising.begin(), rising.end(), 1);
    check(rising, 1250025000);
    for (int trial = 0; trial < 340; ++trial) {
        auto a = t.numbers(t.number(1, 32), 0, 8);
        std::vector<int> items(a.size(), 1);
        bool changed = true;
        while (changed) {
            changed = false;
            for (std::size_t i = 1; i < a.size(); ++i) {
                if (a[i] > a[i - 1] && items[i] <= items[i - 1]) {
                    ++items[i];
                    changed = true;
                }
                if (a[i] < a[i - 1] && items[i] >= items[i - 1]) {
                    ++items[i - 1];
                    changed = true;
                }
            }
        }
        check(a, std::accumulate(items.begin(), items.end(), 0));
    }
    return t.finish();
}
