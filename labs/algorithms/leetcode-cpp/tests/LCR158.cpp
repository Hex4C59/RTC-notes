#include "../submit/LCR158.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <utility>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().inventoryManagement(values), expected, label);
    };

    check({8, 4, 8, 1, 8, 8, 3}, 8);
    check({0}, 0);
    check({2, 2, 9, 9, 9}, 9);
    check({1, 2, 2, 2}, 2);
    check({-3, 5, -3}, -3);
    check({4, 4, 4}, 4);
    std::vector<int> many(50000, 101);
    std::fill(many.begin(), many.begin() + 24999, 5);
    check(many, 101);
    for (int trial = 0; trial < 410; ++trial) {
        int n = t.number(1, 61);
        auto values = t.numbers(n, 0, 120);
        int majority = t.number(0, 120);
        for (int i = 0; i <= n / 2; ++i)
            values[i] = majority;
        for (int i = n - 1; i > 0; --i)
            std::swap(values[i], values[t.number(0, i)]);
        int answer = 0;
        for (int value : values) {
            if (std::count(values.begin(), values.end(), value) > n / 2) {
                answer = value;
                break;
            }
        }
        check(values, answer);
    }
    return t.finish();
}
