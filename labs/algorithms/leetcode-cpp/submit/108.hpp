#include <vector>

class Solution {

    TreeNode* build(const std::vector<int>& values, int begin, int end) {
        if (begin >= end) return nullptr;
        int middle = begin + (end - begin) / 2;
        TreeNode* node = new TreeNode(values[middle]);
        node->left = build(values, begin, middle);
        node->right = build(values, middle + 1, end);
        return node;
    }

public:
    TreeNode* sortedArrayToBST(std::vector<int>& nums) {
        return build(nums, 0, static_cast<int>(nums.size()));
    }
};
