#include "../submit/78.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    auto check = [&](std::vector<int> nums) {
        auto label = show(nums);
        std::vector<std::vector<int>> expected;
        int n = static_cast<int>(nums.size());
        for (int mask = 0; mask < (1 << n); ++mask) {
            std::vector<int> subset;
            for (int i = 0; i < n; ++i)
                if (mask & (1 << i)) subset.push_back(nums[i]);
            std::sort(subset.begin(), subset.end());
            expected.push_back(subset);
        }
        auto actual = solver.subsets(nums);

        for (auto& v : actual)
            std::sort(v.begin(), v.end());
        std::sort(actual.begin(), actual.end());
        std::sort(expected.begin(), expected.end());
        t.eq(actual, expected, label);
    };
    check({2, 5});
    check({0});
    check({-1, 0, 1});
    check({-10, -9, -5, -2, 0, 1, 3, 5, 6, 10});
    for (int trial = 0; trial < 170; ++trial) {
        std::vector<int> a;
        int count = t.number(1, 10);
        while (static_cast<int>(a.size()) < count) {
            int x = t.number(-10, 10);
            if (std::find(a.begin(), a.end(), x) == a.end()) a.push_back(x);
        }
        check(a);
    }
    return t.finish();
}
