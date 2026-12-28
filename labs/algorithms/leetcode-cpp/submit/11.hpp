#include <vector>
#include <algorithm>

class Solution {
public:
    int maxArea(std::vector<int>& height) {
        int left = 0;
        int right = static_cast<int>(height.size()) - 1;
        int best = 0;
        while (left < right) {
            int level = std::min(height[left], height[right]);
            int area = (right - left) * level;
            best = std::max(best, area);
            if (height[left] <= height[right])
                ++left;
            else
                --right;
        }
        return best;
    }
};
