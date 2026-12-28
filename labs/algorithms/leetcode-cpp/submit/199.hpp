#include <queue>
#include <vector>

class Solution {
public:
    std::vector<int> rightSideView(TreeNode* root) {
        std::vector<int> answer;
        if (root == nullptr) return answer;
        std::queue<TreeNode*> nodes;
        nodes.push(root);

        while (!nodes.empty()) {
            int width = static_cast<int>(nodes.size());

            for (int index = 0; index < width; ++index) {
                auto* current = nodes.front();
                nodes.pop();
                if (index == width - 1) answer.push_back(current->val);
                if (current->left != nullptr) nodes.push(current->left);
                if (current->right != nullptr) nodes.push(current->right);
            }
        }
        return answer;
    }
};
