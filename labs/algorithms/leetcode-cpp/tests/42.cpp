#include "../submit/42.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().trap(values), expected, label);
    };

    check({2, 0, 3, 1, 2}, 3);
    check({0}, 0);
    check({2, 0, 2}, 2);
    check({1, 2, 3}, 0);
    check({4, 2, 0, 3, 2, 5}, 9);
    check({5, 1, 2, 1, 3}, 5);
    std::vector<int> basin(20000, 0);
    basin.front() = basin.back() = 100000;
    check(basin, 1999800000);
    for (int trial = 0; trial < 450; ++trial) {
        auto a = t.numbers(t.number(1, 35), 0, 15);
        int total = 0;
        for (int level = 1; level <= 15; ++level) {
            int first = -1;
            for (int i = 0; i < static_cast<int>(a.size()); ++i)
                if (a[i] >= level) {
                    if (first != -1) total += i - first - 1;
                    first = i;
                }
        }
        check(a, total);
    }
    return t.finish();
}
