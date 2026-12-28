#include <stack>

class Solution {
public:
    bool isValidBST(TreeNode* root) {
        std::stack<TreeNode*> pending;
        TreeNode* current = root;
        TreeNode* previous = nullptr;
        while (current != nullptr || !pending.empty()) {
            while (current != nullptr) {
                pending.push(current);
                current = current->left;
            }
            current = pending.top();
            pending.pop();
            if (previous != nullptr && previous->val >= current->val) return false;
            previous = current;
            current = current->right;
        }
        return true;
    }
};
