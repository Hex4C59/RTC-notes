#include <string>
#include <vector>

class Solution {
public:
    std::vector<std::string> summaryRanges(std::vector<int>& nums) {

        std::vector<std::string> result;
        int n = static_cast<int>(nums.size());
        int first = 0;
        while (first < n) {
            int last = first;
            while (last + 1 < n &&
                   static_cast<long long>(nums[last + 1]) - nums[last] == 1) {
                ++last;
            }
            std::string segment = std::to_string(nums[first]);
            if (last > first) segment += "->" + std::to_string(nums[last]);
            result.push_back(segment);
            first = last + 1;
        }
        return result;
    }
};
