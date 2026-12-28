#include "../submit/289.hpp"
#include "../common/check.hpp"
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    using Grid = std::vector<std::vector<int>>;

    auto check = [&](Grid grid) {
        auto expected = grid;
        int rows = static_cast<int>(grid.size()), cols = static_cast<int>(grid[0].size());
        Grid counts(rows, std::vector<int>(cols, 0));
        const int dr[]{-1, -1, -1, 0, 0, 1, 1, 1}, dc[]{-1, 0, 1, -1, 1, -1, 0, 1};
        for (int i = 0; i < rows; ++i)
            for (int j = 0; j < cols; ++j)
                if (grid[i][j]) {
                    for (int k = 0; k < 8; ++k) {
                        int x = i + dr[k], y = j + dc[k];
                        if (x >= 0 && x < rows && y >= 0 && y < cols) ++counts[x][y];
                    }
                }
        for (int i = 0; i < rows; ++i)
            for (int j = 0; j < cols; ++j) {
                if (grid[i][j])
                    expected[i][j] = (counts[i][j] == 2 || counts[i][j] == 3);
                else
                    expected[i][j] = counts[i][j] == 3;
            }
        auto label = show(grid);
        Solution().gameOfLife(grid);
        t.eq(grid, expected, label);
    };
    check({{0, 0, 0}, {1, 1, 1}, {0, 0, 0}});
    check({{1}});
    check({{1, 1}, {1, 1}});
    check({{1, 1, 1}});
    check(Grid(25, std::vector<int>(25, 1)));
    for (int mask = 0; mask < 512; ++mask) {
        Grid grid(3, std::vector<int>(3));
        for (int p = 0; p < 9; ++p)
            grid[p / 3][p % 3] = (mask >> p) & 1;
        check(grid);
    }
    for (int trial = 0; trial < 300; ++trial) {
        int m = t.number(1, 25), n = t.number(1, 25);
        Grid grid(m);
        for (auto& row : grid)
            row = t.numbers(n, 0, 1);
        check(grid);
    }
    return t.finish();
}
