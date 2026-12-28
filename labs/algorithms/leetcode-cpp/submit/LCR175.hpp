#include <queue>

class Solution {
public:
    int calculateDepth(TreeNode* root) {
        if (root == nullptr) return 0;
        std::queue<TreeNode*> waiting;
        waiting.push(root);
        int depth = 0;
        while (!waiting.empty()) {
            int count = static_cast<int>(waiting.size());
            for (int i = 0; i < count; ++i) {
                TreeNode* person = waiting.front();
                waiting.pop();
                if (person->left) waiting.push(person->left);
                if (person->right) waiting.push(person->right);
            }
            ++depth;
        }
        return depth;
    }
};
