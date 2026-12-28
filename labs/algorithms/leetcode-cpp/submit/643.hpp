#include <vector>
#include <algorithm>

class Solution {
public:
    double findMaxAverage(std::vector<int>& nums, int k) {
        long long sum = 0;
        for (int i = 0; i < k; ++i)
            sum += nums[i];
        long long best = sum;
        for (int right = k; right < static_cast<int>(nums.size()); ++right) {
            int leaving = right - k;
            sum -= nums[leaving];
            sum += nums[right];
            best = std::max(best, sum);
        }
        return static_cast<double>(best) / k;
    }
};
