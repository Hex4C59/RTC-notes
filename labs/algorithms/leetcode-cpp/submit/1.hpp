#include <vector>
#include <unordered_map>

class Solution {
public:
    std::vector<int> twoSum(std::vector<int>& nums, int target) {

        std::unordered_map<int, int> position;
        for (int index = 0; index < static_cast<int>(nums.size()); ++index) {
            int needed = target - nums[index];
            auto match = position.find(needed);
            if (match != position.end()) {
                return {match->second, index};
            }
            position[nums[index]] = index;
        }
        return {};
    }
};
