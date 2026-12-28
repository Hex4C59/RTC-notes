#include "../submit/200.hpp"
#include "../common/check.hpp"
#include <set>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Board = std::vector<std::vector<char>>;
    auto check = [&](Board grid, int expected) {
        std::string label = show(grid);
        t.eq(Solution().numIslands(grid), expected, label);
    };
    check({{'1', '1', '0'}, {'0', '1', '0'}, {'1', '0', '1'}}, 3);
    check({{'0'}}, 0);
    check({{'1'}}, 1);
    check({{'1', '0'}, {'0', '1'}}, 2);
    check({{'1', '1'}, {'1', '1'}}, 1);
    check(Board(300, std::vector<char>(300, '1')), 1);
    for (int trial = 0; trial < 250; ++trial) {
        int rows = t.number(1, 6), columns = t.number(1, 6);
        Board grid(rows, std::vector<char>(columns, '0'));
        std::vector<int> labels(rows * columns, -1);
        for (int i = 0; i < rows; ++i) {
            for (int j = 0; j < columns; ++j)
                if (t.number(0, 1)) {
                    grid[i][j] = '1';
                    int pos = i * columns + j;
                    labels[pos] = pos;
                    auto join = [&](int other) {
                        int from = labels[other], to = labels[pos];
                        if (from < 0) return;
                        for (int& value : labels)
                            if (value == from) value = to;
                    };
                    if (i > 0) join(pos - columns);
                    if (j > 0) join(pos - 1);
                }
        }
        std::set<int> distinct(labels.begin(), labels.end());
        distinct.erase(-1);
        check(grid, static_cast<int>(distinct.size()));
    }
    return t.finish();
}
