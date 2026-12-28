#include "../submit/198.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> nums, int expected) {
        std::string input = show(nums);
        t.eq(Solution().rob(nums), expected, input);
    };
    check({4, 5, 4, 1}, 8);
    check({0}, 0);
    check({4, 5, 4}, 8);
    check({1, 2}, 2);
    check({1, 1, 1, 1}, 2);
    check(std::vector<int>(100, 400), 20000);
    for (int trial = 0; trial < 300; ++trial) {
        int n = t.number(1, 12);
        auto nums = t.numbers(n, 0, 13);
        int best = 0;
        for (int mask = 0; mask < (1 << n); ++mask) {
            if ((mask & (mask << 1)) != 0) continue;
            int total = 0;
            for (int i = 0; i < n; ++i)
                if (mask & (1 << i)) total += nums[i];
            best = std::max(best, total);
        }
        check(nums, best);
    }
    return t.finish();
}
