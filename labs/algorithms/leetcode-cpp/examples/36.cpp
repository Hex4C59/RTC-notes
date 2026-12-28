#include "../submit/36.hpp"
#include <iostream>

int main() {
    std::vector<std::vector<char>> board(9, std::vector<char>(9, '.'));
    board[0][0] = '5';
    board[0][3] = '7';
    board[1][2] = '5';
    std::cout << std::boolalpha << Solution().isValidSudoku(board) << '\n';
}
