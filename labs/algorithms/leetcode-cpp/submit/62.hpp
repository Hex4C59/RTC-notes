#include <vector>

class Solution {
public:
    int uniquePaths(int m, int n) {
        std::vector<int> ways(n, 1);
        for (int row = 1; row < m; ++row) {
            for (int col = 1; col < n; ++col) {
                ways[col] += ways[col - 1];
            }
        }
        return ways.back();
    }
};
