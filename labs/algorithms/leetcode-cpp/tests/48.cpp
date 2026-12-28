#include "../submit/48.hpp"
#include "../common/check.hpp"
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    using Grid = std::vector<std::vector<int>>;

    auto check = [&](Grid grid) {
        auto copy = grid;
        auto expected = grid;
        int n = static_cast<int>(grid.size());
        for (int row = 0; row < n; ++row)
            for (int col = 0; col < n; ++col)
                expected[col][n - 1 - row] = copy[row][col];
        Solution().rotate(grid);
        t.eq(grid, expected, show(copy));
        for (int turns = 0; turns < 3; ++turns)
            Solution().rotate(grid);
        t.eq(grid, copy, "four turns " + show(copy));
    };
    check({{1, 2, 3}, {4, 5, 6}, {7, 8, 9}});
    check({{9}});
    check({{1, 2}, {3, 4}});
    for (int n = 1; n <= 20; ++n)
        for (int trial = 0; trial < 10; ++trial) {
            Grid grid(n);
            for (auto& row : grid)
                row = t.numbers(n, -1000, 1000);
            check(grid);
        }
    return t.finish();
}
