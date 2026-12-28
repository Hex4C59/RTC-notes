#include <queue>
#include <vector>

class Solution {
public:
    std::vector<int> decorateRecord(TreeNode* root) {
        std::vector<int> colors;
        if (root == nullptr) return colors;
        std::queue<TreeNode*> pending;
        pending.push(root);
        while (!pending.empty()) {
            TreeNode* lamp = pending.front();
            pending.pop();
            colors.push_back(lamp->val);
            if (lamp->left != nullptr) pending.push(lamp->left);
            if (lamp->right != nullptr) pending.push(lamp->right);
        }
        return colors;
    }
};
