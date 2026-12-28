#include "../submit/518.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <set>
#include <utility>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int amount, std::vector<int> coins, int expected) {
        auto label = show(amount) + " with " + show(coins);
        t.eq(Solution().change(amount, coins), expected, label);
    };
    check(4, {1, 2, 3}, 4);
    check(4, {3, 2, 1}, 4);
    check(0, {2}, 1);
    check(3, {1, 2}, 2);
    check(4, {2}, 1);
    check(7, {2}, 0);
    check(5000, {5000}, 1);
    std::vector<int> even;
    for (int i = 1; i <= 299; ++i)
        even.push_back(2 * i);
    check(4999, even, 0);
    even.push_back(4999);
    check(4999, even, 1);
    for (int trial = 0; trial < 400; ++trial) {
        int total = t.number(0, 23), n = t.number(1, 6);
        std::set<int> distinct;
        while (static_cast<int>(distinct.size()) < n)
            distinct.insert(t.number(1, 14));
        std::vector<int> coins(distinct.begin(), distinct.end());
        int count = 0;
        std::vector<std::pair<int, int>> todo{{0, total}};
        while (!todo.empty()) {
            auto [index, left] = todo.back();
            todo.pop_back();
            if (index == n) {
                if (left == 0) ++count;
                continue;
            }
            for (int rest = left; rest >= 0; rest -= coins[index])
                todo.push_back({index + 1, rest});
        }
        std::reverse(coins.begin(), coins.end());
        check(total, coins, count);
    }
    return t.finish();
}
