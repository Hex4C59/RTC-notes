#include <string>
#include <vector>

class Solution {

    bool follow(std::vector<std::vector<char>>& board, const std::string& word, int row,
                int col, std::size_t index) {
        if (row < 0 || row >= static_cast<int>(board.size()) || col < 0 ||
            col >= static_cast<int>(board[0].size()))
            return false;
        if (board[row][col] != word[index]) return false;
        if (index + 1 == word.size()) return true;
        char saved = board[row][col];
        board[row][col] = '#';
        bool found = follow(board, word, row - 1, col, index + 1) ||
                     follow(board, word, row + 1, col, index + 1) ||
                     follow(board, word, row, col - 1, index + 1) ||
                     follow(board, word, row, col + 1, index + 1);
        board[row][col] = saved;
        return found;
    }

public:
    bool exist(std::vector<std::vector<char>>& board, std::string word) {

        if (word.size() > board.size() * board[0].size()) return false;
        for (int row = 0; row < static_cast<int>(board.size()); ++row) {
            for (int col = 0; col < static_cast<int>(board[0].size()); ++col) {
                if (follow(board, word, row, col, 0)) return true;
            }
        }
        return false;
    }
};
