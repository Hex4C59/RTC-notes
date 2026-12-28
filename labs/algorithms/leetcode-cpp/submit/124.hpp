#include <algorithm>
#include <unordered_map>
#include <vector>

class Solution {
public:
    int maxPathSum(TreeNode* root) {
        std::vector<TreeNode*> order{root};
        for (std::size_t index = 0; index < order.size(); ++index) {
            TreeNode* node = order[index];
            if (node->left != nullptr) order.push_back(node->left);
            if (node->right != nullptr) order.push_back(node->right);
        }
        std::unordered_map<TreeNode*, int> gain;
        gain[nullptr] = 0;
        int best = root->val;
        while (!order.empty()) {
            TreeNode* node = order.back();
            order.pop_back();
            int left = std::max(0, gain.at(node->left));
            int right = std::max(0, gain.at(node->right));
            best = std::max(best, node->val + left + right);
            gain[node] = node->val + std::max(left, right);
        }
        return best;
    }
};
