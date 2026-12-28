class Solution {

    long long total(TreeNode* node, long long prefix) {
        if (node == nullptr) return 0;
        long long current = prefix * 10 + node->val;
        if (node->left == nullptr && node->right == nullptr) return current;
        long long left = total(node->left, current);
        long long right = total(node->right, current);
        return left + right;
    }

public:
    int sumNumbers(TreeNode* root) { return static_cast<int>(total(root, 0)); }
};
