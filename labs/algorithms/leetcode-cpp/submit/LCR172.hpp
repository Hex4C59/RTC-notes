#include <vector>

class Solution {
public:
    int countTarget(std::vector<int>& scores, int target) {
        auto findBoundary = [&](bool includeTargetOnLeft) {
            int left = 0;
            int right = static_cast<int>(scores.size());
            while (left < right) {
                int middle = left + (right - left) / 2;
                if (scores[middle] < target ||
                    (includeTargetOnLeft && scores[middle] == target)) {
                    left = middle + 1;
                } else {
                    right = middle;
                }
            }
            return left;
        };
        int first = findBoundary(false);
        int after = findBoundary(true);
        return after - first;
    }
};
