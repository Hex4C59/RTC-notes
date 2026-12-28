#include <vector>
#include <algorithm>

class Solution {
public:
    int maxSubarraySumCircular(std::vector<int>& nums) {
        int endingMax = nums[0];
        int endingMin = nums[0];
        int best = nums[0];
        int worst = nums[0];
        int total = nums[0];
        for (std::size_t i = 1; i < nums.size(); ++i) {
            int value = nums[i];
            endingMax = std::max(value, endingMax + value);
            endingMin = std::min(value, endingMin + value);
            best = std::max(best, endingMax);
            worst = std::min(worst, endingMin);
            total += value;
        }
        if (best < 0) return best;
        return std::max(best, total - worst);
    }
};
