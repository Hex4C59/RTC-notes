#include "../submit/312.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <numeric>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().maxCoins(values), expected, label);
    };

    check({3, 2, 5, 4}, 106);
    check({0}, 0);
    check({7}, 7);
    check({4, 6}, 30);
    check({2, 1, 4}, 20);
    check({3, 1, 5, 8}, 167);
    check({3, 0, 4}, 16);
    check(std::vector<int>(300, 100), 298010100);
    check(std::vector<int>(300, 0), 0);
    for (int trial = 0; trial < 125; ++trial) {
        int n = t.number(1, 7);
        auto a = t.numbers(n, 0, 7);
        std::vector<int> order(n);
        std::iota(order.begin(), order.end(), 0);
        int most = 0;
        do {
            std::vector<bool> alive(n, true);
            int total = 0;
            for (int burst : order) {
                int prev = burst - 1, next = burst + 1;
                while (prev >= 0 && !alive[prev])
                    --prev;
                while (next < n && !alive[next])
                    ++next;
                total += (prev >= 0 ? a[prev] : 1) * a[burst] * (next < n ? a[next] : 1);
                alive[burst] = false;
            }
            most = std::max(most, total);
        } while (std::next_permutation(order.begin(), order.end()));
        check(a, most);
    }
    return t.finish();
}
