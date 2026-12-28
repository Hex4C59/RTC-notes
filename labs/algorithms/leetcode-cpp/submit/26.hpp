#include <vector>

class Solution {
public:
    int removeDuplicates(std::vector<int>& nums) {

        int kept = 0;
        for (int value : nums) {
            if (kept == 0 || value != nums[kept - 1]) {
                nums[kept] = value;
                ++kept;
            }
        }
        return kept;
    }
};
