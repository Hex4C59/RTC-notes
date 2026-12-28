#include <algorithm>
#include <limits>
#include <stack>

class Solution {
public:
    int getMinimumDifference(TreeNode* root) {
        std::stack<TreeNode*> pending;
        TreeNode* current = root;

        TreeNode* previous = nullptr;
        int best = std::numeric_limits<int>::max();

        while (current != nullptr || !pending.empty()) {
            while (current != nullptr) {
                pending.push(current);
                current = current->left;
            }
            current = pending.top();
            pending.pop();

            if (previous != nullptr) {
                best = std::min(best, current->val - previous->val);
            }
            previous = current;
            current = current->right;
        }
        return best;
    }
};
