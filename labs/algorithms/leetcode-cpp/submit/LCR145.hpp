#include <stack>
#include <utility>

class Solution {
public:
    bool checkSymmetricTree(TreeNode* root) {
        if (!root) return true;
        std::stack<std::pair<TreeNode*, TreeNode*>> pending;
        pending.emplace(root->left, root->right);
        while (!pending.empty()) {
            auto [a, b] = pending.top();
            pending.pop();
            if (!a && !b) continue;
            if (!a || !b || a->val != b->val) return false;
            pending.emplace(a->right, b->left);
            pending.emplace(a->left, b->right);
        }
        return true;
    }
};
