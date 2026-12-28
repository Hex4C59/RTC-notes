#include <string>
#include <vector>

class Solution {

    void place(int row, int n, std::vector<std::string>& board, std::vector<bool>& column,
               std::vector<bool>& falling, std::vector<bool>& rising,
               std::vector<std::vector<std::string>>& result) {
        if (row == n) {
            result.push_back(board);
            return;
        }
        for (int col = 0; col < n; ++col) {
            int down = row - col + n - 1;
            int up = row + col;
            if (column[col] || falling[down] || rising[up]) continue;
            board[row][col] = 'Q';
            column[col] = true;
            falling[down] = true;
            rising[up] = true;
            place(row + 1, n, board, column, falling, rising, result);
            column[col] = false;
            falling[down] = false;
            rising[up] = false;
            board[row][col] = '.';
        }
    }

public:
    std::vector<std::vector<std::string>> solveNQueens(int n) {

        std::vector<std::vector<std::string>> result;
        std::vector<std::string> board(n, std::string(n, '.'));
        std::vector<bool> column(n, false);
        std::vector<bool> falling(2 * n - 1, false);
        std::vector<bool> rising(2 * n - 1, false);
        place(0, n, board, column, falling, rising, result);
        return result;
    }
};
