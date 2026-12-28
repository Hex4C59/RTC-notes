#include <queue>
#include <utility>
#include <vector>

class Solution {
public:
    void solve(std::vector<std::vector<char>>& board) {
        int rows = static_cast<int>(board.size());
        int cols = static_cast<int>(board[0].size());
        std::queue<std::pair<int, int>> pending;
        auto keep = [&](int r, int c) {
            if (r < 0 || r >= rows || c < 0 || c >= cols) return;
            if (board[r][c] != 'O') return;
            board[r][c] = '#';
            pending.emplace(r, c);
        };
        for (int r = 0; r < rows; ++r) {
            keep(r, 0);
            keep(r, cols - 1);
        }
        for (int c = 0; c < cols; ++c) {
            keep(0, c);
            keep(rows - 1, c);
        }
        while (!pending.empty()) {
            auto [r, c] = pending.front();
            pending.pop();
            keep(r - 1, c);
            keep(r + 1, c);
            keep(r, c - 1);
            keep(r, c + 1);
        }
        for (auto& row : board) {
            for (char& cell : row) {
                if (cell == 'O')
                    cell = 'X';
                else if (cell == '#')
                    cell = 'O';
            }
        }
    }
};
