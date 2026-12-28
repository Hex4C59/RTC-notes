#include <algorithm>
#include <vector>

class Solution {
public:
    int lengthByEnding(const std::vector<int>& nums) {
        int n = static_cast<int>(nums.size());
        std::vector<int> length(n, 1);
        int best = 1;
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < i; ++j) {
                if (nums[j] < nums[i]) length[i] = std::max(length[i], length[j] + 1);
            }
            best = std::max(best, length[i]);
        }
        return best;
    }
    int lengthOfLIS(std::vector<int>& nums) {
        std::vector<int> tails;
        for (int value : nums) {
            int left = 0;
            int right = static_cast<int>(tails.size());
            while (left < right) {
                int middle = left + (right - left) / 2;
                if (tails[middle] < value)
                    left = middle + 1;
                else
                    right = middle;
            }
            if (left == static_cast<int>(tails.size()))
                tails.push_back(value);
            else
                tails[left] = value;
        }
        return static_cast<int>(tails.size());
    }
};
