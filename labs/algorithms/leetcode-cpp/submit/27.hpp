#include <vector>

class Solution {
public:
    int removeElement(std::vector<int>& nums, int val) {

        int kept = 0;
        for (int value : nums) {
            if (value != val) {
                nums[kept] = value;
                ++kept;
            }
        }
        return kept;
    }
};
