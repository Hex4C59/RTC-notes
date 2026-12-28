#include "../submit/123.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> prices, int expected) {
        auto label = show(prices);
        t.eq(Solution().maxProfit(prices), expected, label);
    };
    check({3, 7, 2, 6}, 8);
    check({7}, 0);
    check({0, 5}, 5);
    check({9, 8, 6}, 0);
    check({1, 2, 3, 4}, 3);
    check({1, 5, 2, 4, 0, 8}, 12);
    check({0, 2, 0, 2, 0, 2}, 4);
    std::vector<int> longInput(100000);
    for (int day = 1; day < 100000; day += 2)
        longInput[day] = 100000;
    check(longInput, 200000);

    for (int trial = 0; trial < 380; ++trial) {
        int n = t.number(1, 12);
        auto prices = t.numbers(n, 0, 16);
        int limit = 2;
        int best = 0;
        // Choose all action days, alternating buy then sell. No stock remains at the end.
        for (int mask = 0; mask < (1 << n); ++mask) {
            int profit = 0, actions = 0;
            for (int day = 0; day < n; ++day)
                if (mask & (1 << day)) {
                    if (actions % 2 == 0)
                        profit -= prices[day];
                    else
                        profit += prices[day];
                    ++actions;
                }
            if (actions % 2 == 0 && actions / 2 <= limit) best = std::max(best, profit);
        }
        check(prices, best);
    }

    return t.finish();
}
