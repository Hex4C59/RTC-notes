#include "../submit/34.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a, int target) {
        int first = -1, last = -1;
        for (int i = 0; i < static_cast<int>(a.size()); ++i)
            if (a[i] == target) {
                if (first == -1) first = i;
                last = i;
            }
        t.eq(Solution().searchRange(a, target), std::vector<int>{first, last},
             show(a) + " target=" + show(target));
    };
    check({1, 3, 3, 3, 8}, 3);
    check({}, 0);
    check({1}, 1);
    check({2, 4}, 3);
    check({1, 1}, 2);
    check({-1, 3, 3}, 3);
    check(std::vector<int>(100000, 1000000000), 1000000000);
    for (int trial = 0; trial < 430; ++trial) {
        auto a = t.numbers(t.number(0, 55), -9, 9);
        std::sort(a.begin(), a.end());
        check(a, t.number(-11, 11));
    }
    return t.finish();
}
