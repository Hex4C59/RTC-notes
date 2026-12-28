#include <vector>

class Solution {
public:
    void moveZeroes(std::vector<int>& nums) {

        int write = 0;
        for (int value : nums) {
            if (value != 0) {
                nums[write] = value;
                ++write;
            }
        }
        while (write < static_cast<int>(nums.size())) {
            nums[write] = 0;
            ++write;
        }
    }
};
