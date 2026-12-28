#include "../submit/73.hpp"
#include "../common/check.hpp"
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    using Grid = std::vector<std::vector<int>>;

    auto check = [&](Grid grid) {
        auto expected = grid;
        std::vector<bool> rows(grid.size()), cols(grid.front().size());
        for (std::size_t r = 0; r < grid.size(); ++r)
            for (std::size_t c = 0; c < grid[r].size(); ++c) {
                if (grid[r][c] == 0) {
                    rows[r] = true;
                    cols[c] = true;
                }
            }
        for (std::size_t r = 0; r < grid.size(); ++r)
            for (std::size_t c = 0; c < grid[r].size(); ++c) {
                if (rows[r] || cols[c]) expected[r][c] = 0;
            }
        auto label = show(grid);
        Solution().setZeroes(grid);
        t.eq(grid, expected, label);
    };
    check({{1, 2, 3}, {4, 0, 6}, {7, 8, 9}});
    check({{0}});
    check({{1, 0, 3}});
    check({{0, 2}, {3, 4}});
    check({{INT_MIN, INT_MAX}, {2, 0}});
    check({{1, 2}, {0, 3}});
    check(Grid(200, std::vector<int>(200, 0)));
    for (int trial = 0; trial < 400; ++trial) {
        int m = t.number(1, 14), n = t.number(1, 14);
        Grid grid(m);
        for (auto& row : grid)
            row = t.numbers(n, -4, 5);
        check(grid);
    }
    return t.finish();
}
