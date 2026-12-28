#include "../submit/169.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> nums, int expected) {
        const auto input = show(nums);
        t.eq(Solution().majorityElement(nums), expected, input);
    };
    check({3, 1, 2, 2, 3, 2, 2}, 2);
    check({0}, 0);
    check({-3, 2, -3}, -3);
    check({1, 2, 2}, 2);
    check({7, 7, 7}, 7);
    std::vector<int> large(50000, -1000000000);
    std::fill_n(large.begin(), 24999, 1000000000);
    check(large, -1000000000);
    for (int trial = 0; trial < 400; ++trial) {
        int n = t.number(1, 41);
        auto nums = t.numbers(n, -5, 5);
        int m = t.number(-7, 7);
        std::fill_n(nums.begin(), n / 2 + 1, m);
        for (int i = n - 1; i > 0; --i)
            std::swap(nums[i], nums[t.number(0, i)]);
        auto ordered = nums;
        std::sort(ordered.begin(), ordered.end());
        check(nums, ordered[n / 2]);
    }
    return t.finish();
}
