#include <vector>
#include <algorithm>

class Solution {
public:
    bool canJump(std::vector<int>& nums) {
        int farthest = 0;
        int goal = static_cast<int>(nums.size()) - 1;
        for (int i = 0; i <= goal; ++i) {
            if (i > farthest) return false;
            farthest = std::max(farthest, i + nums[i]);
            if (farthest >= goal) return true;
        }
        return false;
    }
};
