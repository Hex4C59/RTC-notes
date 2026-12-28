#include <vector>

class Solution {
public:
    std::vector<std::vector<int>> decorateRecord(TreeNode* root) {
        std::vector<std::vector<int>> rows;
        if (root == nullptr) return rows;
        std::vector<TreeNode*> current{root};
        while (!current.empty()) {
            std::vector<TreeNode*> following;
            rows.emplace_back();
            for (TreeNode* lamp : current) {
                rows.back().push_back(lamp->val);
                if (lamp->left) following.push_back(lamp->left);
                if (lamp->right) following.push_back(lamp->right);
            }
            current.swap(following);
        }
        return rows;
    }
};
