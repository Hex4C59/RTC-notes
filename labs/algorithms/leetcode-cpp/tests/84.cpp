#include "../submit/84.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().largestRectangleArea(values), expected, label);
    };

    check({2, 1, 3, 3, 2}, 6);
    check({0}, 0);
    check({2, 2}, 4);
    check({1, 2, 3}, 4);
    check({2, 1, 2}, 3);
    check({2, 1, 5, 6, 2, 3}, 10);
    check(std::vector<int>(100000, 10000), 1000000000);
    for (int trial = 0; trial < 430; ++trial) {
        auto a = t.numbers(t.number(1, 36), 0, 12);
        int best = 0;
        for (int i = 0; i < static_cast<int>(a.size()); ++i) {
            int shortest = a[i];
            for (int j = i; j < static_cast<int>(a.size()); ++j) {
                shortest = std::min(shortest, a[j]);
                best = std::max(best, (j - i + 1) * shortest);
            }
        }
        check(a, best);
    }
    return t.finish();
}
