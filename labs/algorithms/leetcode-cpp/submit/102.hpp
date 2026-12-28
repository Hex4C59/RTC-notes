#include <queue>
#include <vector>

class Solution {
public:
    std::vector<std::vector<int>> levelOrder(TreeNode* root) {

        std::vector<std::vector<int>> levels;
        if (root == nullptr) return levels;
        std::queue<TreeNode*> pending;
        pending.push(root);
        while (!pending.empty()) {
            int count = static_cast<int>(pending.size());
            std::vector<int> row;
            for (int i = 0; i < count; ++i) {
                TreeNode* node = pending.front();
                pending.pop();
                row.push_back(node->val);
                if (node->left != nullptr) pending.push(node->left);
                if (node->right != nullptr) pending.push(node->right);
            }
            levels.push_back(row);
        }
        return levels;
    }
};
