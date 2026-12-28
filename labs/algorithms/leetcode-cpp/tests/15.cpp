#include "../submit/15.hpp"
#include "../common/check.hpp"
#include <set>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto verify = [&](std::vector<int> a, const std::set<std::vector<int>>& keys) {
        auto label = show(a);
        auto result = Solution().threeSum(a);
        for (auto& row : result)
            std::sort(row.begin(), row.end());
        std::sort(result.begin(), result.end());
        t.eq(result, std::vector<std::vector<int>>(keys.begin(), keys.end()), label);
    };
    auto check = [&](std::vector<int> a) {
        std::set<std::vector<int>> keys;
        for (int i = 0; i < static_cast<int>(a.size()); ++i)
            for (int j = 0; j < i; ++j)
                for (int k = 0; k < j; ++k) {
                    if (a[i] + a[j] + a[k] == 0) {
                        std::vector<int> row{a[i], a[j], a[k]};
                        std::sort(row.begin(), row.end());
                        keys.insert(row);
                    }
                }
        verify(a, keys);
    };
    check({-1, 0, 1, 2, -1});
    check({0, 0, 0});
    check({1, 2, 3});
    check({-2, 1, 1, 1});
    check({-100000, 0, 100000});
    check({-2, 0, 0, 2, 2});
    verify(std::vector<int>(3000, 0), {{0, 0, 0}});
    for (int trial = 0; trial < 360; ++trial)
        check(t.numbers(t.number(3, 16), -7, 7));
    return t.finish();
}
