#include <vector>
#include <algorithm>

class Solution {
public:
    int minimumTotal(std::vector<std::vector<int>>& triangle) {
        std::vector<int> cost = triangle.back();
        for (int row = static_cast<int>(triangle.size()) - 2; row >= 0; --row) {
            for (int col = 0; col <= row; ++col) {
                cost[col] = triangle[row][col] + std::min(cost[col], cost[col + 1]);
            }
        }
        return cost[0];
    }
};
