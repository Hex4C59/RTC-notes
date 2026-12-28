#include <algorithm>
#include <vector>

class Solution {
public:
    int findMinArrowShots(std::vector<std::vector<int>>& points) {

        std::sort(points.begin(), points.end(),
                  [](const auto& a, const auto& b) { return a[1] < b[1]; });
        int arrows = 1;
        int position = points[0][1];
        for (const auto& balloon : points) {
            if (balloon[0] > position) {
                ++arrows;
                position = balloon[1];
            }
        }
        return arrows;
    }
};
