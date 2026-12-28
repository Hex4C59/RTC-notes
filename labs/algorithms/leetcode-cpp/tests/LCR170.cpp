#include "../submit/LCR170.hpp"
#include "../common/check.hpp"
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().reversePairs(values), expected, label);
    };

    check({}, 0);
    check({1}, 0);
    check({4, 1, 3, 2}, 4);
    check({3, 3, 1}, 2);
    check({INT_MAX, INT_MIN}, 1);
    check({0, 0}, 0);
    for (int trial = 0; trial < 720; ++trial) {
        auto values = t.numbers(t.number(0, 55), -14, 14);
        int pairs = 0;
        for (std::size_t i = 0; i < values.size(); ++i) {
            for (std::size_t j = i + 1; j < values.size(); ++j) {
                if (values[i] > values[j]) ++pairs;
            }
        }
        check(values, pairs);
    }
    std::vector<int> descending;
    for (int i = 50000; i > 0; --i)
        descending.push_back(i);
    check(descending, 1249975000);
    check(std::vector<int>(50000, 1), 0);
    return t.finish();
}
