#include <algorithm>
#include <vector>

class Solution {
public:
    int maxSubArray(std::vector<int>& nums) {

        int ending = nums[0];
        int best = nums[0];
        for (int index = 1; index < static_cast<int>(nums.size()); ++index) {
            int value = nums[index];
            ending = std::max(value, ending + value);
            best = std::max(best, ending);
        }
        return best;
    }
};
