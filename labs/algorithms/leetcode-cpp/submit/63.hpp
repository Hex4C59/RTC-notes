#include <algorithm>
#include <vector>

class Solution {
public:
    int uniquePathsWithObstacles(std::vector<std::vector<int>>& obstacleGrid) {
        const long long limit = 2000000000LL;
        std::vector<long long> ways(obstacleGrid.front().size(), 0);
        ways[0] = 1;
        for (const auto& row : obstacleGrid) {
            for (std::size_t col = 0; col < row.size(); ++col) {
                if (row[col] == 1) {
                    ways[col] = 0;
                } else if (col > 0) {
                    ways[col] = std::min(limit, ways[col] + ways[col - 1]);
                }
            }
        }
        return static_cast<int>(ways.back());
    }
};
