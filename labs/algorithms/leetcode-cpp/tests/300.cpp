#include "../submit/300.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    auto check = [&](std::vector<int> nums, int expected) {
        auto input = show(nums);
        t.eq(solver.lengthByEnding(nums), expected, "ending " + input);
        t.eq(solver.lengthOfLIS(nums), expected, "tails " + input);
    };
    check({3, 5, 2, 4, 6, 1}, 3);
    check({2, 2}, 1);
    check({-10000}, 1);
    check({4, 3, 2, 1}, 1);
    check({-2, 0, 0, 2}, 3);
    check({2, 100, 3, 4}, 3);
    std::vector<int> large;
    for (int i = 0; i < 2500; ++i)
        large.push_back(i);
    check(large, 2500);
    check(std::vector<int>(2500, 10000), 1);
    for (int trial = 0; trial < 230; ++trial) {
        int n = t.number(1, 13);
        auto nums = t.numbers(n, -6, 6);
        int best = 0;
        for (int mask = 1; mask < (1 << n); ++mask) {
            int previous = -7, len = 0;
            bool ok = true;
            for (int i = 0; i < n; ++i)
                if (mask & (1 << i)) {
                    if (nums[i] <= previous) {
                        ok = false;
                        break;
                    }
                    previous = nums[i];
                    ++len;
                }
            if (ok) best = std::max(best, len);
        }
        check(nums, best);
    }
    return t.finish();
}
