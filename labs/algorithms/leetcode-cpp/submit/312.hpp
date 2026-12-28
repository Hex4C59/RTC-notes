#include <vector>
#include <algorithm>

class Solution {
public:
    int maxCoins(std::vector<int>& nums) {
        int n = static_cast<int>(nums.size());
        std::vector<int> value(n + 2, 1);
        for (int i = 0; i < n; ++i)
            value[i + 1] = nums[i];
        std::vector<std::vector<int>> best(n + 2, std::vector<int>(n + 2, 0));
        for (int width = 2; width <= n + 1; ++width) {
            for (int left = 0; left + width <= n + 1; ++left) {
                int right = left + width;
                for (int last = left + 1; last < right; ++last) {
                    int reward = value[left] * value[last] * value[right];
                    int candidate = best[left][last] + best[last][right] + reward;
                    best[left][right] = std::max(best[left][right], candidate);
                }
            }
        }
        return best[0][n + 1];
    }
};
