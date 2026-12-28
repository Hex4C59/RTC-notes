#include "../submit/27.hpp"
#include "../common/check.hpp"
#include <iterator>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> nums, int val) {
        std::string input = show(nums) + " remove " + show(val);
        std::vector<int> expected;
        std::copy_if(nums.begin(), nums.end(), std::back_inserter(expected),
                     [&](int x) { return x != val; });
        int kept = Solution().removeElement(nums, val);
        t.eq(kept, static_cast<int>(expected.size()), input);
        t.require(kept >= 0 && kept <= static_cast<int>(nums.size()), input);
        nums.resize(kept);
        std::sort(nums.begin(), nums.end());
        std::sort(expected.begin(), expected.end());
        t.eq(nums, expected, input);
    };
    check({3, 1, 3, 2}, 3);
    check({}, 0);
    check({7, 7}, 7);
    check({1, 1, 2}, 100);
    check({0, 0, 4}, 0);
    check(std::vector<int>(100, 50), 50);
    for (int trial = 0; trial < 400; ++trial) {
        auto input = t.numbers(t.number(0, 100), 0, 7);
        check(input, t.number(0, 8));
    }
    return t.finish();
}
