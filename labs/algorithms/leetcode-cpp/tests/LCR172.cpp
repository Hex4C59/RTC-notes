#include "../submit/LCR172.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> scores, int target) {
        int expected = static_cast<int>(std::count(scores.begin(), scores.end(), target));
        const auto label = show(scores) + " target=" + show(target);
        t.eq(Solution().countTarget(scores, target), expected, label);
    };
    check({}, 1);
    check({1, 3, 3, 3, 7}, 3);
    check({1, 3, 3, 3, 7}, 2);
    check({-1000000000, 1000000000}, -1000000000);
    check({7}, 7);
    check({-1, -1}, -1);
    check(std::vector<int>(100000, 1000000000), 1000000000);
    for (int trial = 0; trial < 720; ++trial) {
        auto scores = t.numbers(t.number(0, 70), -7, 7);
        std::sort(scores.begin(), scores.end());
        check(scores, t.number(-9, 9));
    }
    return t.finish();
}
