#include <array>
#include <string>
#include <vector>
#include <cstddef>

class Solution {

    bool follow(const std::vector<std::vector<char>>& grid, const std::string& target,
                std::vector<std::vector<bool>>& used, int row, int col, std::size_t index) {
        if (row < 0 || row >= static_cast<int>(grid.size()) || col < 0 ||
            col >= static_cast<int>(grid.front().size()))
            return false;
        if (used[row][col] || grid[row][col] != target[index]) return false;
        if (index + 1 == target.size()) return true;

        used[row][col] = true;
        bool found = follow(grid, target, used, row + 1, col, index + 1) ||
                     follow(grid, target, used, row, col + 1, index + 1) ||
                     follow(grid, target, used, row - 1, col, index + 1) ||
                     follow(grid, target, used, row, col - 1, index + 1);
        used[row][col] = false;
        return found;
    }

public:
    bool wordPuzzle(std::vector<std::vector<char>>& grid, std::string target) {

        std::array<int, 256> available{};
        for (const auto& line : grid) {
            for (unsigned char letter : line)
                ++available[letter];
        }
        for (unsigned char letter : target) {
            if (--available[letter] < 0) return false;
        }
        int height = static_cast<int>(grid.size());
        int width = static_cast<int>(grid.front().size());
        std::vector<std::vector<bool>> used(height, std::vector<bool>(width, false));
        for (int row = 0; row < height; ++row) {
            for (int col = 0; col < width; ++col) {
                if (follow(grid, target, used, row, col, 0)) return true;
            }
        }
        return false;
    }
};
