#include <stack>

class Solution {
public:
    int kthSmallest(TreeNode* root, int k) {
        std::stack<TreeNode*> pending;
        TreeNode* current = root;

        while (current != nullptr || !pending.empty()) {
            while (current != nullptr) {
                pending.push(current);
                current = current->left;
            }
            current = pending.top();
            pending.pop();

            --k;
            if (k == 0) return current->val;
            current = current->right;
        }
        return -1;
    }
};
