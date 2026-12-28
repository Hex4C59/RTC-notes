#include <algorithm>
#include <map>
#include <numeric>
#include <utility>
#include <vector>

class Solution {
public:
    int maxPoints(std::vector<std::vector<int>>& points) {
        int best = 1;
        for (const auto& origin : points) {
            std::map<std::pair<int, int>, int> count;
            for (const auto& point : points) {
                int dx = point[0] - origin[0];
                int dy = point[1] - origin[1];
                if (dx == 0 && dy == 0) continue;
                int common = std::gcd(dx, dy);
                dx /= common;
                dy /= common;
                if (dx < 0 || (dx == 0 && dy < 0)) {
                    dx = -dx;
                    dy = -dy;
                }
                int others = ++count[{dx, dy}];
                best = std::max(best, others + 1);
            }
        }
        return best;
    }
};
