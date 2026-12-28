#include <queue>
#include <utility>
#include <vector>

class Solution {
public:
    int numIslands(std::vector<std::vector<char>>& grid) {

        int rows = static_cast<int>(grid.size());
        int columns = static_cast<int>(grid[0].size());
        int islands = 0;
        const int rowStep[4] = {-1, 1, 0, 0};
        const int columnStep[4] = {0, 0, -1, 1};
        std::queue<std::pair<int, int>> pending;
        for (int row = 0; row < rows; ++row) {
            for (int column = 0; column < columns; ++column) {
                if (grid[row][column] != '1') continue;
                ++islands;
                grid[row][column] = '0';
                pending.push({row, column});
                while (!pending.empty()) {
                    auto [r, c] = pending.front();
                    pending.pop();
                    for (int direction = 0; direction < 4; ++direction) {
                        int nextRow = r + rowStep[direction];
                        int nextCol = c + columnStep[direction];
                        if (nextRow < 0 || nextRow >= rows || nextCol < 0 ||
                            nextCol >= columns)
                            continue;
                        if (grid[nextRow][nextCol] != '1') continue;
                        grid[nextRow][nextCol] = '0';
                        pending.push({nextRow, nextCol});
                    }
                }
            }
        }
        return islands;
    }
};
