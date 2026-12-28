#include <vector>
#include <algorithm>
#include <unordered_set>

class Solution {
public:
    int longestConsecutive(std::vector<int>& nums) {
        std::unordered_set<int> values(nums.begin(), nums.end());
        int best = 0;
        for (int start : values) {
            if (values.count(start - 1)) continue;
            int end = start;
            while (values.count(end + 1))
                ++end;
            best = std::max(best, end - start + 1);
        }
        return best;
    }
};
