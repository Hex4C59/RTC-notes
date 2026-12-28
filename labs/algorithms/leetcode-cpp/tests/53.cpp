#include "../submit/53.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> nums, int expected) {
        auto input = show(nums);
        t.eq(Solution().maxSubArray(nums), expected, input);
    };
    check({-2, 3, -1, 4, -5}, 6);
    check({-7}, -7);
    check({-5, -2, -8}, -2);
    check({0, 0}, 0);
    check({5, -100, 6}, 6);
    check(std::vector<int>(100000, 10000), 1000000000);
    check(std::vector<int>(100000, -10000), -10000);
    for (int trial = 0; trial < 500; ++trial) {
        auto nums = t.numbers(t.number(1, 35), -20, 20);
        int best = nums[0];
        for (std::size_t start = 0; start < nums.size(); ++start) {
            int sum = 0;
            for (std::size_t end = start; end < nums.size(); ++end) {
                sum += nums[end];
                best = std::max(best, sum);
            }
        }
        check(nums, best);
    }
    return t.finish();
}
