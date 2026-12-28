#include "../submit/152.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().maxProduct(values), expected, label);
    };

    check({-2, 3, -4}, 24);
    check({-10}, -10);
    check({-2, 0, -1}, 0);
    check({0, -2, -3, 0}, 6);
    check({-2, 3, -4, -1}, 24);
    check({-2, -3, -4}, 12);
    check(std::vector<int>(20000, -1), 1);
    for (int trial = 0; trial < 490; ++trial) {
        int n = t.number(1, 12);
        auto nums = t.numbers(n, -4, 4);
        int best = nums.front();
        for (int start = 0; start < n; ++start) {
            int product = 1;
            for (int end = start; end < n; ++end) {
                product *= nums[end];
                best = std::max(best, product);
            }
        }
        check(nums, best);
    }
    return t.finish();
}
