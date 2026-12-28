#include <vector>

class Solution {
    void search(const std::vector<int>& nums, std::vector<int>& path,
                std::vector<bool>& used, std::vector<std::vector<int>>& answers) {
        if (path.size() == nums.size()) {
            answers.push_back(path);
            return;
        }
        for (int index = 0; index < static_cast<int>(nums.size()); ++index) {
            if (used[index]) continue;
            used[index] = true;
            path.push_back(nums[index]);
            search(nums, path, used, answers);
            path.pop_back();
            used[index] = false;
        }
    }

public:
    std::vector<std::vector<int>> permute(std::vector<int>& nums) {
        std::vector<std::vector<int>> answers;
        std::vector<int> path;
        std::vector<bool> used(nums.size(), false);
        search(nums, path, used, answers);
        return answers;
    }
};
