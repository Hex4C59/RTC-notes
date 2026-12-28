#include <vector>
#include <algorithm>
#include <utility>

class Solution {
public:
    void nextPermutation(std::vector<int>& nums) {
        int n = static_cast<int>(nums.size());
        int pivot = n - 2;
        while (pivot >= 0 && nums[pivot] >= nums[pivot + 1]) {
            --pivot;
        }
        if (pivot >= 0) {
            int next = n - 1;
            while (nums[next] <= nums[pivot]) {
                --next;
            }
            std::swap(nums[pivot], nums[next]);
        }
        std::reverse(nums.begin() + (pivot + 1), nums.end());
    }
};
