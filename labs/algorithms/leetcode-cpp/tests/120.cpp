#include "../submit/120.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Grid = std::vector<std::vector<int>>;
    auto check = [&](Grid triangle, int expected) {
        auto label = show(triangle);
        t.eq(Solution().minimumTotal(triangle), expected, label);
    };
    check({{3}, {1, 5}, {9, 8, -4}, {1, 3, 2, 0}}, 4);
    check({{-9}}, -9);
    check({{1}, {3, 2}}, 3);
    check({{0}, {0, 10}, {50, 1, 40}}, 1);
    check({{0}, {0, 100}, {50, 50, 0}}, 50);
    check({{1}, {2, 3}, {4, -6, 7}}, -3);
    Grid longPath;
    for (int row = 0; row < 200; ++row)
        longPath.emplace_back(row + 1, -10000);
    check(longPath, -2000000);
    for (int trial = 0; trial < 305; ++trial) {
        int n = t.number(1, 11);
        Grid triangle;
        for (int i = 0; i < n; ++i)
            triangle.push_back(t.numbers(i + 1, -12, 12));
        int best = 100000;
        for (int path = 0; path < (1 << (n - 1)); ++path) {
            int col = 0, sum = triangle[0][0];
            for (int row = 1; row < n; ++row) {
                if (path & (1 << (row - 1))) ++col;
                sum += triangle[row][col];
            }
            best = std::min(best, sum);
        }
        check(triangle, best);
    }
    return t.finish();
}
