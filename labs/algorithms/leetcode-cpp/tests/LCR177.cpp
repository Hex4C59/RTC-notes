#include "../submit/LCR177.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <cstdint>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values) {
        auto expected = values;
        std::sort(expected.begin(), expected.end());
        expected.erase(std::unique(expected.begin(), expected.end()), expected.end());
        std::vector<int> odd;
        for (int value : expected)
            if (std::count(values.begin(), values.end(), value) == 1) odd.push_back(value);
        auto actual = Solution().sockCollocation(values);
        std::sort(actual.begin(), actual.end());
        t.eq(actual, odd, show(values));
    };
    check({4, 5, 2, 4, 6, 6});
    check({1, 2, 4, 1, 4, 3, 12, 3});
    for (int trial = 0; trial < 550; ++trial) {
        std::vector<int> values;
        int pairs = t.number(1, 50);
        for (int i = 0; i < pairs; ++i) {
            int v = i * 2 + 1;
            values.push_back(v);
            values.push_back(v);
        }
        int a = 100001 + trial * 2, b = a + 1;
        values.push_back(a);
        values.push_back(b);
        std::shuffle(values.begin(), values.end(), std::mt19937(trial + 91));
        check(values);
    }
    return t.finish();
}
