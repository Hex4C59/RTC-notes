#include "../submit/322.hpp"
#include "../common/check.hpp"
#include <queue>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> coins, int total, int expected) {
        auto input = show(coins) + " amount=" + show(total);
        t.eq(Solution().coinChange(coins, total), expected, input);
    };
    check({1, 3, 4}, 6, 2);
    check({2}, 3, -1);
    check({2}, 0, 0);
    check({1}, 10000, 10000);
    check({2147483647, 2}, 4, 2);
    check({3, 4}, 5, -1);
    check({2, 5}, 4, 2);
    for (int trial = 0; trial < 400; ++trial) {
        auto coins = t.numbers(t.number(1, 6), 1, 12);
        std::sort(coins.begin(), coins.end());
        coins.erase(std::unique(coins.begin(), coins.end()), coins.end());
        int target = t.number(0, 36);
        std::queue<int> pending;
        pending.push(0);
        std::vector<int> steps(target + 1, -1);
        steps[0] = 0;
        while (!pending.empty()) {
            int total = pending.front();
            pending.pop();
            for (int coin : coins) {
                int next = total + coin;
                if (next <= target && steps[next] == -1) {
                    steps[next] = steps[total] + 1;
                    pending.push(next);
                }
            }
        }
        check(coins, target, steps[target]);
    }
    return t.finish();
}
