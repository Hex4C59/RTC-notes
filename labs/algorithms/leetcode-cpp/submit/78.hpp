#include <vector>

class Solution {

    void decide(const std::vector<int>& nums, std::size_t index, std::vector<int>& path,
                std::vector<std::vector<int>>& result) {
        if (index == nums.size()) {
            result.push_back(path);
            return;
        }
        decide(nums, index + 1, path, result);
        path.push_back(nums[index]);
        decide(nums, index + 1, path, result);
        path.pop_back();
    }

public:
    std::vector<std::vector<int>> subsets(std::vector<int>& nums) {

        std::vector<int> path;
        std::vector<std::vector<int>> result;
        decide(nums, 0, path, result);
        return result;
    }
};
