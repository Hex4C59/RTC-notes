#include "../submit/215.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> nums, int k, int expected) {
        auto label = show(nums) + " k=" + show(k);
        t.eq(Solution().findKthLargest(nums, k), expected, label);
    };
    check({4, 2, 4, 5, 1}, 3, 4);
    check({-10000}, 1, -10000);
    check({9, 9}, 2, 9);
    check({-10000, 10000}, 1, 10000);
    check({-3, -7, -5}, 3, -7);
    check(std::vector<int>(100000, 0), 100000, 0);
    for (int trial = 0; trial < 400; ++trial) {
        auto nums = t.numbers(t.number(1, 80), -30, 30);
        auto copy = nums;
        std::sort(copy.begin(), copy.end());
        int k = t.number(1, static_cast<int>(nums.size()));
        check(nums, k, copy[copy.size() - k]);
    }
    return t.finish();
}
