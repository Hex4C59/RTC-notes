#include <vector>

class Solution {
public:
    bool findTargetIn2DPlants(std::vector<std::vector<int>>& plants, int target) {
        if (plants.empty() || plants.front().empty()) return false;
        int row = static_cast<int>(plants.size()) - 1;
        int col = 0;
        int width = static_cast<int>(plants.front().size());
        while (row >= 0 && col < width) {
            int height = plants[row][col];
            if (height == target) return true;
            if (height > target)
                --row;
            else
                ++col;
        }
        return false;
    }
};
