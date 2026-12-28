#include "../submit/54.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Grid = std::vector<std::vector<int>>;
    auto check = [&](Grid grid) {
        int m = static_cast<int>(grid.size()), n = static_cast<int>(grid[0].size());
        const int dr[]{0, 1, 0, -1}, dc[]{1, 0, -1, 0};
        std::vector<std::vector<bool>> seen(m, std::vector<bool>(n, false));
        std::vector<int> expected;
        int r = 0, c = 0, dir = 0;
        for (int i = 0; i < m * n; ++i) {
            expected.push_back(grid[r][c]);
            seen[r][c] = true;
            int x = r + dr[dir], y = c + dc[dir];
            if (x < 0 || x >= m || y < 0 || y >= n || seen[x][y]) dir = (dir + 1) % 4;
            r += dr[dir];
            c += dc[dir];
        }
        t.eq(Solution().spiralOrder(grid), expected, show(grid));
    };
    check({{1, 2, 3}, {4, 5, 6}, {7, 8, 9}});
    check({{1}});
    check({{1, 2, 3}});
    check({{1}, {2}, {3}});
    for (int m = 1; m <= 10; ++m)
        for (int n = 1; n <= 10; ++n) {
            Grid grid(m);
            for (auto& row : grid)
                row = t.numbers(n, -100, 100);
            check(grid);
        }
    return t.finish();
}
