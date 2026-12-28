#include "../submit/36.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Board = std::vector<std::vector<char>>;
    Board empty(9, std::vector<char>(9, '.'));
    auto check = [&](Board board) {
        bool ok = true;
        for (int p = 0; p < 81; ++p) {
            int r = p / 9, c = p % 9;
            if (board[r][c] == '.') continue;
            for (int q = 0; q < p; ++q) {
                int x = q / 9, y = q % 9;
                if (board[r][c] != board[x][y]) continue;
                if (x == r || y == c || (x / 3 == r / 3 && y / 3 == c / 3)) ok = false;
            }
        }
        t.eq(Solution().isValidSudoku(board), ok, show(board));
    };
    check(empty);
    auto a = empty;
    a[0][0] = '5';
    a[0][3] = '7';
    a[1][2] = '5';
    check(a);
    a = empty;
    a[0][0] = '9';
    a[0][8] = '9';
    check(a);
    a[0][8] = '.';
    a[8][0] = '9';
    check(a);
    for (int r = 0; r < 9; ++r)
        for (int c = 0; c < 9; ++c)
            a[r][c] = static_cast<char>('1' + (3 * r + r / 3 + c) % 9);
    check(a);
    for (int i = 0; i < 360; ++i) {
        auto b = empty;
        int fill = t.number(0, 55);
        for (int j = 0; j < fill; ++j) {
            int r = t.number(0, 8), c = t.number(0, 8);
            b[r][c] = static_cast<char>('1' + t.number(0, 8));
        }
        check(b);
    }
    return t.finish();
}
