#include "../submit/41.hpp"
#include "../common/check.hpp"
#include <set>
#include <numeric>
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().firstMissingPositive(values), expected, label);
    };

    check({3, 4, -1, 1}, 2);
    check({1}, 2);
    check({0}, 1);
    check({1, 1}, 2);
    check({2, 3, 1}, 4);
    check({INT_MIN, INT_MAX}, 1);
    std::vector<int> large(100000);
    std::iota(large.begin(), large.end(), 1);
    check(large, 100001);
    for (int trial = 0; trial < 400; ++trial) {
        auto a = t.numbers(t.number(1, 50), -7, 17);
        std::set<int> seen(a.begin(), a.end());
        int missing = 1;
        while (seen.count(missing))
            ++missing;
        check(a, missing);
    }
    return t.finish();
}
