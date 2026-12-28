#include "../submit/LCR179.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values, int target) {
        auto original = values;
        auto result = Solution().twoSum(values, target);
        auto label =
            show(original) + " target=" + show(target) + " returned " + show(result);
        bool found = false;
        bool valid = false;
        for (int first = 0; first < static_cast<int>(original.size()); ++first) {
            for (int second = first + 1; second < static_cast<int>(original.size());
                 ++second) {
                int a = original[first], b = original[second];
                if (a + b != target) continue;
                found = true;
                if (result == std::vector<int>{a, b} || result == std::vector<int>{b, a})
                    valid = true;
            }
        }
        t.require(found ? valid : result.empty(), label);
    };
    check({2, 5, 6, 9, 14}, 11);
    check({2, 5, 6, 9, 14}, 15);
    check({2}, 4);
    check({2, 2}, 4);
    check({1, 3, 4}, 6);
    check({1000000, 1000000}, 2000000);
    for (int trial = 0; trial < 450; ++trial) {
        auto values = t.numbers(t.number(1, 30), 1, 25);
        std::sort(values.begin(), values.end());
        check(values, t.number(1, 50));
    }
    std::vector<int> large(100000, 1);
    large.back() = 999999;
    auto result = Solution().twoSum(large, 1000000);
    std::sort(result.begin(), result.end());
    t.eq(result, std::vector<int>({1, 999999}), "100000 items");
    return t.finish();
}
