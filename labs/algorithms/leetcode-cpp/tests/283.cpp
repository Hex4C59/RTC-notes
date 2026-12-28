#include "../submit/283.hpp"
#include "../common/check.hpp"
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> nums) {
        std::string input = show(nums);
        auto expected = nums;
        std::stable_partition(expected.begin(), expected.end(),
                              [](int value) { return value != 0; });
        Solution().moveZeroes(nums);
        t.eq(nums, expected, input);
    };
    check({0, 4, 0, -2});
    check({0});
    check({9});
    check({0, 0, 1});
    check({-1, 5, 7});
    check({0, INT_MIN, 0, INT_MAX});
    auto large = std::vector<int>(10000, 0);
    large.back() = 1;
    check(large);
    for (int trial = 0; trial < 400; ++trial)
        check(t.numbers(t.number(1, 36), -2, 2));
    return t.finish();
}
