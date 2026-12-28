#include "../submit/35.hpp"
#include "../common/check.hpp"
#include <numeric>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> nums, int target, int expected) {
        const auto input = show(nums) + " target=" + show(target);
        t.eq(Solution().searchInsert(nums, target), expected, input);
    };
    check({1, 3, 5, 8}, 4, 2);
    check({2}, 2, 0);
    check({2}, 3, 1);
    check({2}, -1, 0);
    check({-3, -1, 2}, -1, 1);
    std::vector<int> large(10000);
    std::iota(large.begin(), large.end(), 0);
    check(large, 10000, 10000);
    for (int trial = 0; trial < 400; ++trial) {
        auto nums = t.numbers(t.number(1, 35), -42, 42);
        int target = t.number(-50, 50);
        std::sort(nums.begin(), nums.end());
        nums.erase(std::unique(nums.begin(), nums.end()), nums.end());
        int expected = 0;
        for (int x : nums)
            if (x < target) ++expected;
        check(nums, target, expected);
    }
    return t.finish();
}
