#include "../submit/240.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Grid = std::vector<std::vector<int>>;
    auto check = [&](Grid grid, int target) {
        bool found = false;
        for (const auto& row : grid)
            for (int value : row)
                if (value == target) found = true;
        t.eq(Solution().searchMatrix(grid, target), found, show(grid) + " " + show(target));
    };
    check({{1, 4, 8}, {2, 5, 9}, {3, 7, 11}}, 7);
    check({{1}}, 1);
    check({{2}}, 1);
    check({{1, 4}, {2, 5}}, 2);
    check({{-1000000000, 1000000000}}, 0);
    Grid large(300, std::vector<int>(300));
    for (int r = 0; r < 300; ++r)
        for (int c = 0; c < 300; ++c)
            large[r][c] = 2 * (r + c);
    check(large, 599);
    for (int trial = 0; trial < 280; ++trial) {
        int m = t.number(1, 18), n = t.number(1, 18);
        Grid grid(m, std::vector<int>(n));
        for (int r = 0; r < m; ++r)
            for (int c = 0; c < n; ++c)
                grid[r][c] =
                    std::max(r > 0 ? grid[r - 1][c] : -100, c > 0 ? grid[r][c - 1] : -100) +
                    t.number(1, 9);
        check(grid, t.number(-110, 125));
        int r = t.number(0, m - 1), c = t.number(0, n - 1);
        check(grid, grid[r][c]);
    }
    return t.finish();
}
