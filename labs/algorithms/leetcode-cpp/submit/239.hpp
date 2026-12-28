#include <deque>
#include <vector>

class Solution {
public:
    std::vector<int> maxSlidingWindow(std::vector<int>& nums, int k) {

        std::deque<int> candidates;
        std::vector<int> result;
        for (int right = 0; right < static_cast<int>(nums.size()); ++right) {
            int left = right - k + 1;
            while (!candidates.empty() && candidates.front() < left) {
                candidates.pop_front();
            }
            while (!candidates.empty() && nums[candidates.back()] <= nums[right]) {
                candidates.pop_back();
            }
            candidates.push_back(right);
            if (left >= 0) result.push_back(nums[candidates.front()]);
        }
        return result;
    }
};
