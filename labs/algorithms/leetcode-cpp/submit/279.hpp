#include <algorithm>
#include <vector>

class Solution {
public:
    int numSquares(int n) {
        std::vector<int> fewest(n + 1, n + 1);
        fewest[0] = 0;
        for (int total = 1; total <= n; ++total) {
            for (int root = 1; root * root <= total; ++root) {
                int square = root * root;
                int previous = total - square;
                fewest[total] = std::min(fewest[total], fewest[previous] + 1);
            }
        }
        return fewest[n];
    }
};
