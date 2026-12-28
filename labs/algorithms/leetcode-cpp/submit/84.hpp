#include <vector>
#include <algorithm>

class Solution {
public:
    int largestRectangleArea(std::vector<int>& heights) {
        int n = static_cast<int>(heights.size());
        int best = 0;
        std::vector<int> pending;
        for (int right = 0; right <= n; ++right) {
            while (!pending.empty() &&
                   (right == n || heights[pending.back()] >= heights[right])) {
                int height = heights[pending.back()];
                pending.pop_back();
                int left = pending.empty() ? -1 : pending.back();
                int width = right - left - 1;
                best = std::max(best, height * width);
            }
            if (right < n) pending.push_back(right);
        }
        return best;
    }
};
