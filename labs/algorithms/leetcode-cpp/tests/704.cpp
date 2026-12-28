#include "../submit/704.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values, int target, int expected) {
        auto input = show(values) + " target=" + show(target);
        t.eq(Solution().search(values, target), expected, input);
    };
    check({-4, 0, 3, 6, 7, 12}, 6, 3);
    check({-4, 0, 3, 6, 7, 12}, 5, -1);
    check({4}, 4, 0);
    check({4}, 3, -1);
    check({4}, 6, -1);
    check({2, 7}, 7, 1);
    check({2, 7}, 2, 0);
    std::vector<int> large;
    for (int x = -9999; x <= 9999; x += 2)
        large.push_back(x);
    check(large, -9999, 0);
    check(large, 9999, 9999);
    check(large, 2, -1);
    for (int trial = 0; trial < 680; ++trial) {
        auto a = t.numbers(t.number(1, 65), -70, 70);
        std::sort(a.begin(), a.end());
        a.erase(std::unique(a.begin(), a.end()), a.end());
        int target = t.number(-80, 80);
        int expected = -1;
        for (int i = 0; i < static_cast<int>(a.size()); ++i)
            if (a[i] == target) expected = i;
        check(a, target, expected);
    }
    return t.finish();
}
