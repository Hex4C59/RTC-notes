#include <algorithm>
#include <vector>

class Solution {

    void fill(const std::vector<int>& values, int first, int remaining,
              std::vector<int>& path, std::vector<std::vector<int>>& result) {
        if (remaining == 0) {
            result.push_back(path);
            return;
        }
        for (int i = first; i < static_cast<int>(values.size()); ++i) {
            if (values[i] > remaining) break;
            path.push_back(values[i]);
            fill(values, i, remaining - values[i], path, result);
            path.pop_back();
        }
    }

public:
    std::vector<std::vector<int>> combinationSum(std::vector<int>& candidates, int target) {

        std::vector<int> path;
        std::vector<std::vector<int>> result;

        auto values = candidates;
        std::sort(values.begin(), values.end());
        fill(values, 0, target, path, result);
        return result;
    }
};
