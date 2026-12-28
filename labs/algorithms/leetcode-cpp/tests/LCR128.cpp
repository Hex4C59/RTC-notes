#include "../submit/LCR128.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().inventoryManagement(values), expected, label);
    };

    check({3, 3, 3, 1, 3}, 1);
    check({3, 1, 3, 3, 3}, 1);
    check({7}, 7);
    check({-5000, -1, 5000}, -5000);
    check({2, 1}, 1);
    check(std::vector<int>(5000, 7), 7);
    for (int trial = 0; trial < 600; ++trial) {
        auto values = t.numbers(t.number(1, 35), -4, 4);
        std::sort(values.begin(), values.end());
        int minimum = values.front();
        for (std::size_t i = 0; i < values.size(); ++i) {
            check(values, minimum);
            std::rotate(values.begin(), values.begin() + 1, values.end());
        }
    }
    return t.finish();
}
