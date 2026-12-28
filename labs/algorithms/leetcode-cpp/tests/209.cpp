#include "../submit/209.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> nums, int target, int expected) {
        const auto input = show(nums) + " target=" + show(target);
        t.eq(Solution().minSubArrayLen(target, nums), expected, input);
    };
    check({2, 1, 4, 3}, 7, 2);
    check({5}, 5, 1);
    check({1}, 2, 0);
    check({1, 7}, 7, 1);
    check({1, 1, 9}, 9, 1);
    check({1, 2}, 2, 1);
    check({2, 2, 2}, 5, 3);
    check(std::vector<int>(100000, 10000), 1000000000, 100000);
    for (int trial = 0; trial < 600; ++trial) {
        auto nums = t.numbers(t.number(1, 30), 1, 9);
        int target = t.number(1, 100);
        int n = static_cast<int>(nums.size()), best = n + 1;
        for (int start = 0; start < n; ++start) {
            int sum = 0;
            for (int end = start; end < n; ++end) {
                sum += nums[end];
                if (sum >= target) best = std::min(best, end - start + 1);
            }
        }
        check(nums, target, best == n + 1 ? 0 : best);
    }
    return t.finish();
}
