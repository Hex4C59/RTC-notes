#include "../submit/26.hpp"
#include "../common/check.hpp"
#include <set>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> nums) {
        std::string input = show(nums);
        std::set<int> distinct(nums.begin(), nums.end());
        int kept = Solution().removeDuplicates(nums);
        t.eq(kept, static_cast<int>(distinct.size()), input);
        t.require(nums.size() >= distinct.size(), input);
        nums.resize(kept);
        t.eq(nums, std::vector<int>(distinct.begin(), distinct.end()), input);
    };
    check({1, 1, 3, 3, 5});
    check({0});
    check({-100, 100});
    check({2, 2, 2});
    check({-1, 0, 0, 1});
    check(std::vector<int>(30000, -100));
    for (int trial = 0; trial < 400; ++trial) {
        auto nums = t.numbers(t.number(1, 40), -6, 6);
        std::sort(nums.begin(), nums.end());
        check(nums);
    }
    return t.finish();
}
