#include <vector>
#include <algorithm>

class Solution {
public:
    std::vector<std::vector<int>> insert(std::vector<std::vector<int>>& intervals,
                                         std::vector<int>& newInterval) {

        int start = newInterval[0];
        int end = newInterval[1];
        int n = static_cast<int>(intervals.size());
        int i = 0;
        std::vector<std::vector<int>> result;
        while (i < n && intervals[i][1] < start) {
            result.push_back(intervals[i]);
            ++i;
        }
        while (i < n && intervals[i][0] <= end) {
            start = std::min(start, intervals[i][0]);
            end = std::max(end, intervals[i][1]);
            ++i;
        }
        result.push_back({start, end});
        while (i < n) {
            result.push_back(intervals[i]);
            ++i;
        }
        return result;
    }
};
