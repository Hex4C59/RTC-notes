#include "../submit/122.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().maxProfit(values), expected, label);
    };

    check({2, 5, 3, 6, 7}, 7);
    check({0}, 0);
    check({6, 5, 2}, 0);
    check({1, 5, 1, 5}, 8);
    check({1, 1, 2}, 1);
    std::vector<int> many(30000, 0);
    for (std::size_t i = 1; i < many.size(); i += 2)
        many[i] = 10000;
    check(many, 150000000);
    for (int trial = 0; trial < 300; ++trial) {
        auto a = t.numbers(t.number(1, 12), 0, 20);
        int best = 0;
        for (unsigned mask = 0; mask < (1u << a.size()); ++mask) {
            bool holding = false;
            int balance = 0;
            for (std::size_t day = 0; day < a.size(); ++day)
                if (mask & (1u << day)) {
                    balance += holding ? a[day] : -a[day];
                    holding = !holding;
                }
            if (!holding) best = std::max(best, balance);
        }
        check(a, best);
    }
    return t.finish();
}
