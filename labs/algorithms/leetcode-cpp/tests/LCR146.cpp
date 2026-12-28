#include "../submit/LCR146.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<std::vector<int>> grid) {
        std::vector<int> expected;
        int height = static_cast<int>(grid.size()),
            width = grid.empty() ? 0 : static_cast<int>(grid.front().size());
        std::vector<std::vector<bool>> seen(height, std::vector<bool>(width));
        const int dr[]{0, 1, 0, -1}, dc[]{1, 0, -1, 0};
        int row = 0, col = 0, dir = 0;
        for (int used = 0; used < height * width; ++used) {
            expected.push_back(grid[row][col]);
            seen[row][col] = true;
            int r = row + dr[dir], c = col + dc[dir];
            if (r < 0 || r >= height || c < 0 || c >= width || seen[r][c])
                dir = (dir + 1) % 4;
            row += dr[dir];
            col += dc[dir];
        }
        auto label = show(grid);
        t.eq(Solution().spiralArray(grid), expected, label);
    };
    check({});
    check({{}, {}});
    check({{1, 2, 3, 4}, {5, 6, 7, 8}, {9, 10, 11, 12}});
    for (int rows = 1; rows <= 15; ++rows) {
        for (int cols = 1; cols <= 15; ++cols) {
            int next = 0;
            std::vector<std::vector<int>> grid(rows, std::vector<int>(cols));
            for (auto& row : grid)
                for (auto& value : row)
                    value = ++next;
            check(grid);
        }
    }
    check(std::vector<std::vector<int>>(100, std::vector<int>(100, 1)));
    return t.finish();
}
