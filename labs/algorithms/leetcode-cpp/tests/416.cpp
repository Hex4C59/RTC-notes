#include "../submit/416.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, bool expected) {
        const auto label = show(values);
        t.eq(Solution().canPartition(values), expected, label);
    };

    check({1, 2, 5}, false);
    check({1, 2, 3}, true);
    check({1}, false);
    check({2}, false);
    check({2, 2}, true);
    check({1, 2, 4}, false);
    check({1, 5, 11, 5}, true);
    check({2, 3, 3, 4}, true);
    check(std::vector<int>(200, 100), true);
    for (int trial = 0; trial < 300; ++trial) {
        int n = t.number(1, 14);
        auto a = t.numbers(n, 1, 20);
        bool same = false;
        for (int mask = 0; mask < (1 << n); ++mask) {
            int left = 0, right = 0;
            for (int i = 0; i < n; ++i)
                if (mask & (1 << i))
                    left += a[i];
                else
                    right += a[i];
            if (left == right) {
                same = true;
                break;
            }
        }
        check(a, same);
    }
    return t.finish();
}
