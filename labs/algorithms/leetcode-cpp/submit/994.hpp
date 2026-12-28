#include <queue>
#include <utility>
#include <vector>

class Solution {
public:
    int orangesRotting(std::vector<std::vector<int>>& grid) {
        int rows = static_cast<int>(grid.size());
        int cols = static_cast<int>(grid[0].size());
        int fresh = 0;
        std::queue<std::pair<int, int>> active;
        for (int r = 0; r < rows; ++r) {
            for (int c = 0; c < cols; ++c) {
                if (grid[r][c] == 1) ++fresh;
                if (grid[r][c] == 2) active.emplace(r, c);
            }
        }
        const int dr[] = {-1, 1, 0, 0};
        const int dc[] = {0, 0, -1, 1};
        int minutes = 0;
        while (fresh > 0 && !active.empty()) {
            int count = static_cast<int>(active.size());
            for (int i = 0; i < count; ++i) {
                auto [r, c] = active.front();
                active.pop();
                for (int dir = 0; dir < 4; ++dir) {
                    int nextRow = r + dr[dir];
                    int nextCol = c + dc[dir];
                    if (nextRow < 0 || nextRow >= rows || nextCol < 0 || nextCol >= cols)
                        continue;
                    if (grid[nextRow][nextCol] != 1) continue;
                    grid[nextRow][nextCol] = 2;
                    --fresh;
                    active.emplace(nextRow, nextCol);
                }
            }
            ++minutes;
        }
        return fresh == 0 ? minutes : -1;
    }
};
