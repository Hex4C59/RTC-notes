#include "../submit/502.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int k, int initial, std::vector<int> profits,
                     std::vector<int> capital) {
        int n = static_cast<int>(profits.size()), best = initial;
        std::vector<int> balance(1 << n, -1);
        balance[0] = initial;
        for (int mask = 0; mask < (1 << n); ++mask) {
            if (balance[mask] < 0) continue;
            best = std::max(best, balance[mask]);
            int count = 0;
            for (int j = 0; j < n; ++j)
                if (mask & (1 << j)) ++count;
            if (count >= k) continue;
            for (int j = 0; j < n; ++j)
                if (!(mask & (1 << j)) && balance[mask] >= capital[j])
                    balance[mask | (1 << j)] = balance[mask] + profits[j];
        }
        auto label =
            show(k) + " " + show(initial) + " " + show(profits) + " " + show(capital);
        t.eq(Solution().findMaximizedCapital(k, initial, profits, capital), best, label);
    };
    check(2, 1, {1, 4, 2, 6}, {0, 3, 0, 5});
    check(1, 0, {3}, {1});
    check(5, 0, {1}, {0});
    check(2, 1, {0, 4}, {1, 2});
    check(2, 0, {1, 2, 3}, {0, 1, 1});
    for (int trial = 0; trial < 430; ++trial) {
        int n = t.number(1, 9);
        int k = t.number(1, n + 2), w = t.number(0, 9);
        auto profit = t.numbers(n, 0, 10);
        auto capital = t.numbers(n, 0, 25);
        check(k, w, profit, capital);
    }
    std::vector<int> many(100000, 10000), required(100000, 1000000000);
    t.eq(Solution().findMaximizedCapital(100000, 1000000000, many, required), 2000000000,
         "max size");

    return t.finish();
}
