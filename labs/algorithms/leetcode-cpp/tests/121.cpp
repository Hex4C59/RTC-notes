#include "../submit/121.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> prices, int expected) {
        const auto input = show(prices);
        t.eq(Solution().maxProfit(prices), expected, input);
    };
    check({7, 2, 5, 1, 4}, 3);
    check({8}, 0);
    check({5, 1}, 0);
    check({0, 0, 0}, 0);
    check({0, 10000}, 10000);
    std::vector<int> large(100000, 3);
    large.back() = 10000;
    check(large, 9997);
    for (int trial = 0; trial < 400; ++trial) {
        auto prices = t.numbers(t.number(1, 30), 0, 80);
        int best = 0;
        for (std::size_t i = 0; i < prices.size(); ++i) {
            for (std::size_t j = i + 1; j < prices.size(); ++j)
                best = std::max(best, prices[j] - prices[i]);
        }
        check(prices, best);
    }
    return t.finish();
}
