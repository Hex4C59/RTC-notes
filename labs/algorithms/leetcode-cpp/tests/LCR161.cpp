#include "../submit/LCR161.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().maxSales(values), expected, label);
    };

    check({-3, 4, -1, 3, -5}, 6);
    check({-9}, -9);
    check({-4, -2, -3}, -2);
    check({0, 0}, 0);
    check({2, -4, 6}, 6);
    check(std::vector<int>(100000, 100), 10000000);
    check(std::vector<int>(100000, -100), -100);
    for (int trial = 0; trial < 470; ++trial) {
        auto values = t.numbers(t.number(1, 60), -100, 100);
        int best = values.front();
        for (std::size_t start = 0; start < values.size(); ++start) {
            int sum = 0;
            for (std::size_t end = start; end < values.size(); ++end) {
                sum += values[end];
                best = std::max(best, sum);
            }
        }
        check(values, best);
    }
    return t.finish();
}
