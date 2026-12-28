#include "../submit/51.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    const int known[] = {0, 1, 0, 0, 2, 10, 4, 40, 92, 352};
    for (int n = 1; n <= 9; ++n) {

        std::vector<int> columns(n);
        for (int row = 0; row < n; ++row)
            columns[row] = row;
        std::vector<std::vector<std::string>> layouts;
        do {
            bool safe = true;
            for (int row = 0; row < n && safe; ++row)
                for (int previous = 0; previous < row; ++previous)
                    if (std::abs(columns[row] - columns[previous]) == row - previous) {
                        safe = false;
                        break;
                    }
            if (safe) {
                std::vector<std::string> board(n, std::string(n, '.'));
                for (int r = 0; r < n; ++r)
                    board[r][columns[r]] = 'Q';
                layouts.push_back(board);
            }
        } while (std::next_permutation(columns.begin(), columns.end()));
        t.eq(static_cast<int>(layouts.size()), known[n], show(n));
        auto actual = solver.solveNQueens(n);
        std::sort(layouts.begin(), layouts.end());
        std::sort(actual.begin(), actual.end());
        t.eq(actual, layouts, show(n));
    }
    return t.finish();
}
