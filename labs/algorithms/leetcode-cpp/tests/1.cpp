#include "../submit/1.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> nums, int target, int a, int b) {
        std::string input = show(nums) + " target=" + show(target);
        const auto original = nums;
        auto result = Solution().twoSum(nums, target);
        t.eq(result.size(), std::size_t(2), input);
        std::sort(result.begin(), result.end());
        t.eq(result, std::vector<int>{a, b}, input);
        t.eq(static_cast<long long>(original[a]) + original[b],
             static_cast<long long>(target), input);
    };
    check({3, 2, 4}, 6, 1, 2);
    check({3, 3}, 6, 0, 1);
    check({0, -1, 1}, 0, 1, 2);
    check({-1000000000, 0, 1000000000}, 1000000000, 1, 2);
    std::vector<int> large(10000, 0);
    large[9998] = 4;
    large.back() = 3;
    check(large, 7, 9998, 9999);
    int tested = 0;
    for (int trial = 0; trial < 5000 && tested < 400; ++trial) {
        auto nums = t.numbers(t.number(2, 10), -8, 8);
        int target = t.number(-9, 9);
        int count = 0, a = -1, b = -1;
        for (int i = 0; i < static_cast<int>(nums.size()); ++i) {
            for (int j = i + 1; j < static_cast<int>(nums.size()); ++j) {
                if (nums[i] + nums[j] == target) {
                    ++count;
                    a = i;
                    b = j;
                }
            }
        }
        if (count == 1) {
            check(nums, target, a, b);
            ++tested;
        }
    }
    t.require(tested >= 300, "enough unique solutions");
    return t.finish();
}
