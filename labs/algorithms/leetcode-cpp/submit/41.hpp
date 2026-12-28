#include <vector>
#include <utility>

class Solution {
public:
    int firstMissingPositive(std::vector<int>& nums) {
        int n = static_cast<int>(nums.size());
        for (int index = 0; index < n; ++index) {
            while (nums[index] >= 1 && nums[index] <= n) {
                int home = nums[index] - 1;
                if (nums[home] == nums[index]) break;
                std::swap(nums[index], nums[home]);
            }
        }
        for (int index = 0; index < n; ++index) {
            if (nums[index] != index + 1) return index + 1;
        }
        return n + 1;
    }
};
