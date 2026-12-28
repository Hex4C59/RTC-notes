#include "../submit/188.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int k, std::vector<int> prices, int expected) {
        auto input = show(k) + " " + show(prices);
        t.eq(Solution().maxProfit(k, prices), expected, input);
    };
    check(2, {4, 1, 6, 2, 8}, 11);
    check(1, {4, 1, 6, 2, 8}, 7);
    check(1, {2}, 0);
    check(7, {6, 2, 1}, 0);
    check(100, {0, 7}, 7);
    check(2, {0, 2, 0, 2, 0, 2}, 4);
    check(3, {0, 2, 0, 2, 0, 2}, 6);
    check(2, {1, 2, 3}, 2);
    std::vector<int> longInput(1000);
    for (int day = 1; day < 1000; day += 2)
        longInput[day] = 1000;
    check(100, longInput, 100000);

    for (int trial = 0; trial < 380; ++trial) {
        int n = t.number(1, 12);
        auto prices = t.numbers(n, 0, 16);
        int limit = t.number(1, 7);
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
        check(limit, prices, best);
    }

    return t.finish();
}
