#include <queue>
#include <vector>

class Solution {
public:
    std::vector<double> averageOfLevels(TreeNode* root) {
        std::vector<double> answer;
        if (root == nullptr) return answer;
        std::queue<TreeNode*> nodes;
        nodes.push(root);

        while (!nodes.empty()) {
            int width = static_cast<int>(nodes.size());
            long long sum = 0;
            for (int index = 0; index < width; ++index) {
                auto* current = nodes.front();
                nodes.pop();
                sum += current->val;
                if (current->left != nullptr) nodes.push(current->left);
                if (current->right != nullptr) nodes.push(current->right);
            }
            answer.push_back(static_cast<double>(sum) / width);
        }
        return answer;
    }
};
