#include <vector>
#include <utility>

class Solution {
public:
    void sortColors(std::vector<int>& nums) {
        int zeros = 0;
        int scan = 0;
        int end = static_cast<int>(nums.size());
        while (scan < end) {
            if (nums[scan] == 0) {
                std::swap(nums[zeros], nums[scan]);
                ++zeros;
                ++scan;
            } else if (nums[scan] == 1) {
                ++scan;
            } else {
                --end;
                std::swap(nums[scan], nums[end]);
            }
        }
    }
};
