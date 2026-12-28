#include <vector>

class Solution {
public:
    std::vector<int> twoSum(std::vector<int>& price, int target) {
        int left = 0;
        int right = static_cast<int>(price.size()) - 1;
        while (left < right) {
            int total = price[left] + price[right];
            if (total == target) return {price[left], price[right]};
            if (total < target)
                ++left;
            else
                --right;
        }
        return {};
    }
};
