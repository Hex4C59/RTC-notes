#include "../submit/137.hpp"
#include "../common/check.hpp"
#include <set>
#include <map>
#include <limits>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().singleNumber(values), expected, label);
    };

    check({5, 2, 5, 5}, 2);
    check({-1}, -1);
    check({3, -2, 3, 3}, -2);
    check({5, 3, 5, 5}, 3);
    int low = std::numeric_limits<int>::min(), high = std::numeric_limits<int>::max();
    check({low, 0, 0, 0}, low);
    check({low, low, high, low}, high);
    check({-9, -9, -9, 0}, 0);
    std::vector<int> big{low};
    for (int k = 0; k < 9999; ++k)
        big.insert(big.end(), 3, k);
    check(big, low);
    for (int trial = 0; trial < 290; ++trial) {
        int count = t.number(1, 20);
        std::set<int> keys;
        while (static_cast<int>(keys.size()) < count)
            keys.insert(t.number(low, high));
        int unpaired = t.number(0, count - 1), index = 0;
        std::vector<int> values;
        for (int value : keys)
            values.insert(values.end(), index++ == unpaired ? 1 : 3, value);
        for (int i = static_cast<int>(values.size()) - 1; i > 0; --i)
            std::swap(values[i], values[t.number(0, i)]);
        std::map<int, int> freq;
        for (int v : values)
            ++freq[v];
        for (auto [v, times] : freq)
            if (times == 1) check(values, v);
    }
    return t.finish();
}
