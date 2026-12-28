#include "../submit/80.hpp"
#include "../common/check.hpp"
#include <map>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values) {
        auto input = show(values);
        std::map<int, int> count;
        std::vector<int> keep;
        for (int x : values)
            if (++count[x] <= 2) keep.push_back(x);
        int result = Solution().removeDuplicates(values);
        t.eq(result, static_cast<int>(keep.size()), input);
        t.require(values.size() >= keep.size(), input);
        values.resize(result);
        t.eq(values, keep, input);
    };
    check({1, 1, 1, 2, 2, 3});
    check({0});
    check({-1, -1, -1});
    check({1, 2, 2, 2, 3, 3, 3});
    check(std::vector<int>(30000, -10000));
    for (int trial = 0; trial < 350; ++trial) {
        auto nums = t.numbers(t.number(1, 50), -6, 6);
        std::sort(nums.begin(), nums.end());
        check(nums);
    }
    return t.finish();
}
