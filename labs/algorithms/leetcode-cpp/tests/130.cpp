#include "../submit/130.hpp"
#include "../common/check.hpp"
#include <functional>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Rows = std::vector<std::string>;
    auto check = [&](Rows input, const Rows& expected) {
        std::vector<std::vector<char>> board;
        for (const auto& row : input)
            board.emplace_back(row.begin(), row.end());
        Solution().solve(board);
        Rows result;
        for (const auto& row : board)
            result.emplace_back(row.begin(), row.end());
        t.eq(result, expected, show(input));
    };
    check({"XXXX", "XOXX", "XXOX", "XXOX"}, {"XXXX", "XXXX", "XXOX", "XXOX"});
    check({"O"}, {"O"});
    check({"X"}, {"X"});
    check({"XOOX"}, {"XOOX"});
    check({"XXX", "XOX", "XXX"}, {"XXX", "XXX", "XXX"});
    Rows many(200, std::string(200, 'O'));
    check(many, many);
    for (int trial = 0; trial < 300; ++trial) {
        int rows = t.number(1, 7), cols = t.number(1, 7);
        Rows input;
        for (int i = 0; i < rows; ++i)
            input.push_back(t.word(cols, "OX"));
        Rows expected = input;
        for (int i = 1; i < rows - 1; ++i)
            for (int j = 1; j < cols - 1; ++j) {
                if (input[i][j] != 'O') continue;
                auto available = input;
                std::function<bool(int, int)> canEscape = [&](int r, int c) {
                    if (available[r][c] != 'O') return false;
                    if (!r || !c || r == rows - 1 || c == cols - 1) return true;
                    available[r][c] = 'X';
                    return canEscape(r + 1, c) || canEscape(r - 1, c) ||
                           canEscape(r, c + 1) || canEscape(r, c - 1);
                };
                if (!canEscape(i, j)) expected[i][j] = 'X';
            }
        check(input, expected);
    }
    return t.finish();
}
