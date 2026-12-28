#include "../submit/46.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    auto check = [&](std::vector<int> nums) {
        auto sorted = nums;
        std::sort(sorted.begin(), sorted.end());
        std::vector<std::vector<int>> expected;
        do {
            expected.push_back(sorted);
        } while (std::next_permutation(sorted.begin(), sorted.end()));
        auto input = show(nums);
        auto result = solver.permute(nums);
        std::sort(result.begin(), result.end());
        t.eq(result, expected, input);
    };
    check({1, 2, 3});
    check({0});
    check({-10, 10});
    check({-3, -1, 0, 8, 9, 10});
    for (int trial = 0; trial < 120; ++trial) {
        int n = t.number(1, 6);
        std::vector<int> nums;
        while (static_cast<int>(nums.size()) < n) {
            int value = t.number(-10, 10);
            if (std::find(nums.begin(), nums.end(), value) == nums.end())
                nums.push_back(value);
        }
        check(nums);
    }
    return t.finish();
}
