#include <algorithm>

class Solution {
    int height(TreeNode* node, int& longest) {
        if (node == nullptr) return 0;
        int left = height(node->left, longest);
        int right = height(node->right, longest);
        longest = std::max(longest, left + right);
        return 1 + std::max(left, right);
    }

public:
    int diameterOfBinaryTree(TreeNode* root) {
        int longest = 0;
        height(root, longest);
        return longest;
    }
};
