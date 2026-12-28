#include <queue>
#include <vector>

class Solution {
public:
    std::vector<std::vector<int>> zigzagLevelOrder(TreeNode* root) {
        std::vector<std::vector<int>> answer;
        if (root == nullptr) return answer;
        std::queue<TreeNode*> nodes;
        nodes.push(root);
        bool forward = true;
        while (!nodes.empty()) {
            int width = static_cast<int>(nodes.size());
            std::vector<int> row(width);
            for (int index = 0; index < width; ++index) {
                auto* current = nodes.front();
                nodes.pop();
                int position = forward ? index : width - 1 - index;
                row[position] = current->val;
                if (current->left != nullptr) nodes.push(current->left);
                if (current->right != nullptr) nodes.push(current->right);
            }
            answer.push_back(row);
            forward = !forward;
        }
        return answer;
    }
};
