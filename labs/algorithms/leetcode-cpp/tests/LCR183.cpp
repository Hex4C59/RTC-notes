#include "../submit/LCR183.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> heights, int limit) {
        std::vector<int> expected;
        for (int start = 0; limit > 0 && start + limit <= static_cast<int>(heights.size());
             ++start) {
            auto from = heights.begin() + start;
            expected.push_back(*std::max_element(from, from + limit));
        }
        auto label = show(heights) + " limit=" + show(limit);
        t.eq(Solution().maxAltitude(heights, limit), expected, label);
    };
    check({}, 0);
    check({5, 5, 2, 4, 1, 6}, 3);
    check({4, 4, 1}, 2);
    check({-10000, -5, -6, -10000}, 3);
    check({7}, 1);
    check({-10000, 10000}, 2);
    for (int trial = 0; trial < 380; ++trial) {
        int n = t.number(1, 25);
        auto heights = t.numbers(n, -6, 6);
        for (int limit = 1; limit <= n; ++limit)
            check(heights, limit);
    }
    std::vector<int> stress(100000, 2);
    t.eq(Solution().maxAltitude(stress, 50000), std::vector<int>(50001, 2),
         "equal values stress");
    return t.finish();
}
