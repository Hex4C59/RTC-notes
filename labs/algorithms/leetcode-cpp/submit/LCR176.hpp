#include <algorithm>

class Solution {

    int balancedHeight(TreeNode* node) {
        if (node == nullptr) return 0;
        int left = balancedHeight(node->left);
        if (left < 0) return -1;
        int right = balancedHeight(node->right);
        if (right < 0) return -1;
        if (left > right + 1 || right > left + 1) return -1;
        return 1 + std::max(left, right);
    }

public:
    bool isBalanced(TreeNode* root) { return balancedHeight(root) >= 0; }
};
