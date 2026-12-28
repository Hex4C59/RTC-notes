#include <queue>
#include <utility>

class Solution {
    bool mirror(TreeNode* a, TreeNode* b) {
        if (a == nullptr || b == nullptr) return a == b;
        if (a->val != b->val) return false;
        if (!mirror(a->left, b->right)) return false;
        return mirror(a->right, b->left);
    }

public:
    bool isSymmetric(TreeNode* root) {
        return root == nullptr || mirror(root->left, root->right);
    }
    bool iterative(TreeNode* root) {
        if (root == nullptr) return true;
        std::queue<std::pair<TreeNode*, TreeNode*>> pending;
        pending.emplace(root->left, root->right);
        while (!pending.empty()) {
            auto [a, b] = pending.front();
            pending.pop();
            if (a == nullptr && b == nullptr) continue;
            if (a == nullptr || b == nullptr || a->val != b->val) return false;
            pending.emplace(a->left, b->right);
            pending.emplace(a->right, b->left);
        }
        return true;
    }
};
