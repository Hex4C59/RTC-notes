#include <vector>
#include <algorithm>

class Solution {
public:
    int jump(std::vector<int>& nums) {
        int goal = static_cast<int>(nums.size()) - 1;
        int end = 0;
        int farthest = 0;
        int jumps = 0;
        for (int i = 0; i < goal; ++i) {
            farthest = std::max(farthest, i + nums[i]);
            if (i == end) {
                ++jumps;
                end = farthest;
            }
        }
        return jumps;
    }
};
