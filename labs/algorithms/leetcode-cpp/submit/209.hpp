#include <vector>
#include <algorithm>

class Solution {
public:
    int minSubArrayLen(int target, std::vector<int>& nums) {

        int n = static_cast<int>(nums.size());
        int left = 0;
        int best = n + 1;
        long long sum = 0;
        for (int right = 0; right < n; ++right) {
            sum += nums[right];
            while (sum >= target) {
                best = std::min(best, right - left + 1);
                sum -= nums[left];
                ++left;
            }
        }
        if (best == n + 1) return 0;
        return best;
    }
};
