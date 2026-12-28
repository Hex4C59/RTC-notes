#include "../submit/LCR159.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> stock, int cnt) {
        auto label = show(stock) + " cnt=" + show(cnt);
        auto expected = stock;
        std::sort(expected.begin(), expected.end());
        expected.resize(cnt);
        auto result = Solution().inventoryManagement(stock, cnt);
        std::sort(result.begin(), result.end());
        t.eq(result, expected, label);
    };
    check({}, 0);
    check({7, 3, 5, 2, 5, 1}, 3);
    check({5}, 1);
    check({0, 10000, 0}, 1);
    check({1, 2, 2, 2, 7}, 3);
    check({4, 4, 4}, 2);
    for (int trial = 0; trial < 620; ++trial) {
        auto values = t.numbers(t.number(1, 32), 0, 12);
        for (int cnt = 0; cnt <= static_cast<int>(values.size()); ++cnt)
            check(values, cnt);
    }
    check(std::vector<int>(10000, 10000), 5000);
    std::vector<int> ordered;
    for (int i = 0; i < 10000; ++i)
        ordered.push_back(i);
    check(ordered, 9500);
    std::reverse(ordered.begin(), ordered.end());
    check(ordered, 13);
    return t.finish();
}
