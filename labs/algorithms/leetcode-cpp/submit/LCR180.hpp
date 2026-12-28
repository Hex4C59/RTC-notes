#include <vector>

class Solution {
public:
    std::vector<std::vector<int>> fileCombination(int target) {
        std::vector<std::vector<int>> groups;
        int left = 1, right = 1;
        int sum = 1;
        while (left <= target / 2) {
            if (sum < target) {
                ++right;
                sum += right;
            } else {
                if (sum == target) {
                    groups.emplace_back();
                    for (int id = left; id <= right; ++id)
                        groups.back().push_back(id);
                }
                sum -= left;
                ++left;
            }
        }
        return groups;
    }
};
