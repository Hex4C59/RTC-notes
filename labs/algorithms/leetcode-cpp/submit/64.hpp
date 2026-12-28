#include <algorithm>
#include <vector>

class Solution {
public:
    int minPathSum(std::vector<std::vector<int>>& grid) {
        std::vector<int> cost(grid.front().size());
        cost[0] = grid[0][0];
        for (std::size_t col = 1; col < cost.size(); ++col) {
            cost[col] = cost[col - 1] + grid[0][col];
        }
        for (std::size_t row = 1; row < grid.size(); ++row) {
            cost[0] += grid[row][0];
            for (std::size_t col = 1; col < cost.size(); ++col) {
                cost[col] = std::min(cost[col], cost[col - 1]) + grid[row][col];
            }
        }
        return cost.back();
    }
};
