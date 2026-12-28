#include "../submit/11.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().maxArea(values), expected, label);
    };

    check({2, 0, 3, 1, 2}, 8);
    check({0, 0}, 0);
    check({2, 9}, 2);
    check({1, 4, 3}, 3);
    check({1, 2, 4, 3}, 4);
    check(std::vector<int>(100000, 10000), 999990000);
    for (int trial = 0; trial < 500; ++trial) {
        auto a = t.numbers(t.number(2, 50), 0, 30);
        int best = 0;
        for (int i = 0; i < static_cast<int>(a.size()); ++i)
            for (int j = i + 1; j < static_cast<int>(a.size()); ++j)
                best = std::max(best, (j - i) * std::min(a[i], a[j]));
        check(a, best);
    }
    return t.finish();
}
