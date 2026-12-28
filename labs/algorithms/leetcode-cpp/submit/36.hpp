#include <array>
#include <vector>

class Solution {
public:
    bool isValidSudoku(std::vector<std::vector<char>>& board) {

        std::array<std::array<bool, 9>, 9> rows{};
        std::array<std::array<bool, 9>, 9> cols{};
        std::array<std::array<bool, 9>, 9> boxes{};
        for (int row = 0; row < 9; ++row) {
            for (int col = 0; col < 9; ++col) {
                char symbol = board[row][col];
                if (symbol == '.') continue;
                int digit = symbol - '1';
                int box = (row / 3) * 3 + col / 3;
                if (rows[row][digit] || cols[col][digit] || boxes[box][digit]) {
                    return false;
                }
                rows[row][digit] = true;
                cols[col][digit] = true;
                boxes[box][digit] = true;
            }
        }
        return true;
    }
};
