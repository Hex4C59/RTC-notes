#include <vector>
#include <unordered_map>

class Solution {
public:
    bool containsNearbyDuplicate(std::vector<int>& nums, int k) {

        std::unordered_map<int, int> latest;
        for (int i = 0; i < static_cast<int>(nums.size()); ++i) {
            int value = nums[i];
            auto previous = latest.find(value);
            if (previous != latest.end() && i - previous->second <= k) return true;
            latest[value] = i;
        }
        return false;
    }
};
