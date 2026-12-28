#include "../submit/56.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Intervals = std::vector<std::vector<int>>;
    auto check = [&](Intervals intervals, const Intervals& expected) {
        auto input = show(intervals);
        auto result = Solution().merge(intervals);
        std::sort(result.begin(), result.end());
        t.eq(result, expected, input);
    };
    check({{5, 7}, {1, 4}, {2, 3}, {4, 5}, {9, 9}}, {{1, 7}, {9, 9}});
    check({{0, 0}}, {{0, 0}});
    check({{1, 4}, {4, 5}}, {{1, 5}});
    check({{0, 0}, {1, 1}}, {{0, 0}, {1, 1}});
    check({{1, 6}, {2, 3}}, {{1, 6}});
    check(Intervals(10000, {0, 10000}), {{0, 10000}});
    for (int trial = 0; trial < 400; ++trial) {
        Intervals intervals;
        int n = t.number(1, 18);
        std::vector<bool> covered(41, false);
        for (int i = 0; i < n; ++i) {
            int a = t.number(0, 20), b = t.number(0, 20);
            if (a > b) std::swap(a, b);
            intervals.push_back({a, b});
            for (int x = 2 * a; x <= 2 * b; ++x)
                covered[x] = true;
        }
        Intervals expected;
        for (int x = 0; x <= 40; ++x) {
            if (!covered[x]) continue;
            int first = x;
            while (x < 40 && covered[x + 1])
                ++x;
            expected.push_back({first / 2, x / 2});
        }
        check(intervals, expected);
    }
    return t.finish();
}
