#include <algorithm>
#include <vector>

class Solution {
public:
    std::vector<std::vector<int>> merge(std::vector<std::vector<int>>& intervals) {

        std::sort(intervals.begin(), intervals.end());
        std::vector<std::vector<int>> merged;
        for (const auto& interval : intervals) {
            int start = interval[0];
            int end = interval[1];
            if (merged.empty() || start > merged.back()[1]) {
                merged.push_back(interval);
            } else {
                merged.back()[1] = std::max(merged.back()[1], end);
            }
        }
        return merged;
    }
};
