#include "../submit/560.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> nums, int k, int expected) {
        const auto input = show(nums) + " k=" + show(k);
        t.eq(Solution().subarraySum(nums, k), expected, input);
    };
    check({1, -1, 1}, 1, 3);
    check({2}, 2, 1);
    check({0}, 0, 1);
    check({0, 0}, 0, 3);
    check({1}, 0, 0);
    check({-2, -3, 5}, -5, 1);
    check({2, -1, 2}, 3, 1);
    check({-1000}, 10000000, 0);
    check(std::vector<int>(20000, 0), 0, 200010000);
    for (int trial = 0; trial < 700; ++trial) {
        auto nums = t.numbers(t.number(1, 35), -4, 4);
        int k = t.number(-8, 8);
        int expected = 0;
        for (std::size_t i = 0; i < nums.size(); ++i) {
            int sum = 0;
            for (std::size_t j = i; j < nums.size(); ++j) {
                sum += nums[j];
                if (sum == k) ++expected;
            }
        }
        check(nums, k, expected);
    }
    return t.finish();
}
