#include "../submit/189.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> nums, int k) {
        std::string input = show(nums) + " k=" + show(k);
        std::vector<int> expected(nums.size());
        for (std::size_t i = 0; i < nums.size(); ++i)
            expected[(i + k) % nums.size()] = nums[i];
        Solution().rotate(nums, k);
        t.eq(nums, expected, input);
    };
    check({1, 2, 3, 4, 5}, 2);
    check({0}, 100000);
    check({1, 2, 3}, 0);
    check({1, 2}, 3);
    check({2, 3}, 2);
    check(t.numbers(100000, -50, 50), 99999);
    for (int trial = 0; trial < 350; ++trial) {
        auto nums = t.numbers(t.number(1, 35), -15, 15);
        check(nums, t.number(0, 200));
    }
    return t.finish();
}
