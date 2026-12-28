#include <vector>

class Solution {
public:
    void gameOfLife(std::vector<std::vector<int>>& board) {

        int rows = static_cast<int>(board.size());
        int cols = static_cast<int>(board.front().size());
        for (int row = 0; row < rows; ++row) {
            for (int col = 0; col < cols; ++col) {
                int neighbors = 0;
                for (int r = row - 1; r <= row + 1; ++r) {
                    for (int c = col - 1; c <= col + 1; ++c) {
                        if (r < 0 || r >= rows || c < 0 || c >= cols) continue;
                        if (r == row && c == col) continue;
                        neighbors += board[r][c] & 1;
                    }
                }
                bool alive = board[row][col] == 1;
                if (neighbors == 3 || (alive && neighbors == 2)) {
                    board[row][col] |= 2;
                }
            }
        }
        for (auto& line : board) {
            for (int& cell : line)
                cell >>= 1;
        }
    }
};
