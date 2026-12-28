#include "../submit/63.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <string>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Grid = std::vector<std::vector<int>>;
    auto check = [&](Grid grid, int expected) {
        auto input = show(grid);
        t.eq(Solution().uniquePathsWithObstacles(grid), expected, input);
    };
    check({{0, 1, 0}, {0, 0, 0}, {0, 0, 0}}, 3);
    check({{0}}, 1);
    check({{1}}, 0);
    check({{0, 1, 0}}, 0);
    check({{0}, {1}}, 0);
    check({{0}, {1}, {0}}, 0);
    check({{0, 0}, {0, 1}}, 0);
    check({{0, 0, 0}, {0, 1, 0}, {0, 0, 0}}, 2);
    check(Grid(17, std::vector<int>(18)), 1166803110);
    Grid dead(100, std::vector<int>(100, 0));
    for (int c = 1; c < 100; ++c)
        dead[98][c] = 1;
    check(dead, 1);
    for (int trial = 0; trial < 460; ++trial) {
        int rows = t.number(1, 7), cols = t.number(1, 7);
        Grid grid(rows, std::vector<int>(cols));
        for (auto& row : grid)
            for (int& cell : row)
                cell = t.number(0, 4) == 0;
        std::string moves(rows - 1, 'D');
        moves += std::string(cols - 1, 'R');
        int count = 0;
        do {
            int r = 0, c = 0;
            bool valid = !grid[0][0];
            for (char step : moves) {
                if (step == 'D')
                    ++r;
                else
                    ++c;
                if (grid[r][c]) valid = false;
            }
            if (valid) ++count;
        } while (std::next_permutation(moves.begin(), moves.end()));
        check(grid, count);
    }
    return t.finish();
}
