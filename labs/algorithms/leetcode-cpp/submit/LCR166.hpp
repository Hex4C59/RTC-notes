#include <algorithm>
#include <limits>
#include <stdexcept>
#include <vector>

class Solution {
public:
    int jewelleryValue(std::vector<std::vector<int>>& frame) {
        int width = static_cast<int>(frame.front().size());
        std::vector<long long> best(width, 0);
        for (const auto& row : frame) {
            for (int col = 0; col < width; ++col) {
                long long above = best[col];
                long long left = col == 0 ? 0 : best[col - 1];
                best[col] = std::max(above, left) + row[col];
            }
        }
        if (best.back() > std::numeric_limits<int>::max()) {
            throw std::overflow_error("result does not fit in int");
        }
        return static_cast<int>(best.back());
    }
};
