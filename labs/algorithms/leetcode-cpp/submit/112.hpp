class Solution {
public:
    bool hasPathSum(TreeNode* root, int targetSum) {
        if (root == nullptr) return false;
        if (root->left == nullptr && root->right == nullptr) return targetSum == root->val;
        int remaining = targetSum - root->val;
        if (hasPathSum(root->left, remaining)) return true;
        return hasPathSum(root->right, remaining);
    }
};
