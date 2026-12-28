#include <vector>

class Solution {
public:
    std::vector<int> searchRange(std::vector<int>& nums, int target) {

        int n = static_cast<int>(nums.size());
        auto boundary = [&](bool skipEqual) {
            int left = 0;
            int right = n;
            while (left < right) {
                int mid = left + (right - left) / 2;
                if (nums[mid] < target || (skipEqual && nums[mid] == target)) {
                    left = mid + 1;
                } else {
                    right = mid;
                }
            }
            return left;
        };
        int first = boundary(false);
        if (first == n || nums[first] != target) return {-1, -1};
        int after = boundary(true);
        return {first, after - 1};
    }
};
