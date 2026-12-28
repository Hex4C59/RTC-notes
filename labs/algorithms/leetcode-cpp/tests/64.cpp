#include "../submit/64.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <string>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Grid = std::vector<std::vector<int>>;
    auto check = [&](Grid grid, int expected) {
        auto input = show(grid);
        t.eq(Solution().minPathSum(grid), expected, input);
    };
    check({{1, 2, 1}, {1, 9, 1}, {8, 1, 1}}, 6);
    check({{7}}, 7);
    check({{1, 2}}, 3);
    check({{0, 0}}, 0);
    check({{1}, {0}, {5}}, 6);
    check({{1, 2, 3}, {4, 5, 6}}, 12);
    check(Grid(200, std::vector<int>(200, 200)), 79800);
    for (int trial = 0; trial < 330; ++trial) {
        int rows = t.number(1, 6), cols = t.number(1, 6);
        Grid grid(rows);
        for (auto& row : grid)
            row = t.numbers(cols, 0, 12);
        std::string moves(rows - 1, 'D');
        moves += std::string(cols - 1, 'R');
        int smallest = 100000;
        do {
            int r = 0, c = 0, sum = grid[0][0];
            for (char step : moves) {
                if (step == 'D')
                    ++r;
                else
                    ++c;
                sum += grid[r][c];
            }
            smallest = std::min(smallest, sum);
        } while (std::next_permutation(moves.begin(), moves.end()));
        check(grid, smallest);
    }
    return t.finish();
}
