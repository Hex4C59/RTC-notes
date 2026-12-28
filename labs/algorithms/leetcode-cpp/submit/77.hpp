#include <vector>

class Solution {

    void choose(int first, int n, int missing, std::vector<int>& path,
                std::vector<std::vector<int>>& result) {
        if (missing == 0) {
            result.push_back(path);
            return;
        }
        int last = n - missing + 1;
        for (int value = first; value <= last; ++value) {
            path.push_back(value);
            choose(value + 1, n, missing - 1, path, result);
            path.pop_back();
        }
    }

public:
    std::vector<std::vector<int>> combine(int n, int k) {

        std::vector<int> path;
        std::vector<std::vector<int>> result;
        choose(1, n, k, path, result);
        return result;
    }
};
