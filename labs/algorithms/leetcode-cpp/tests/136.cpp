#include "../submit/136.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> nums, int expected) {
        const auto input = show(nums);
        t.eq(Solution().singleNumber(nums), expected, input);
    };
    check({4, 1, 4, 2, 1}, 2);
    check({0}, 0);
    check({-2, 0, 0}, -2);
    check({-3, -3, 0}, 0);
    check({30000, -30000, 30000}, -30000);
    std::vector<int> large{30000};
    for (int value = 0; value < 14999; ++value) {
        large.push_back(value);
        large.push_back(value);
    }
    check(large, 30000);
    for (int trial = 0; trial < 400; ++trial) {
        std::vector<int> nums;
        int pairs = t.number(0, 20), one = t.number(-10, 10);
        nums.push_back(one);
        for (int i = 0; i < pairs; ++i) {
            int value = i - 11;
            if (value >= one) ++value;
            nums.push_back(value);
            nums.push_back(value);
        }
        for (int i = static_cast<int>(nums.size()) - 1; i > 0; --i)
            std::swap(nums[i], nums[t.number(0, i)]);
        int expected = 0;
        for (int value : nums)
            if (std::count(nums.begin(), nums.end(), value) == 1) expected = value;
        check(nums, expected);
    }
    return t.finish();
}
