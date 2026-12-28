#include <vector>
#include <algorithm>

class Solution {
public:
    int maxProduct(std::vector<int>& nums) {
        int largest = nums[0];
        int smallest = nums[0];
        int best = nums[0];
        for (std::size_t i = 1; i < nums.size(); ++i) {
            int value = nums[i];
            int extendLarge = largest * value;
            int extendSmall = smallest * value;
            largest = std::max({value, extendLarge, extendSmall});
            smallest = std::min({value, extendLarge, extendSmall});
            best = std::max(best, largest);
        }
        return best;
    }
};
