#include <stack>
#include <vector>

class Solution {
public:
    std::vector<int> inorderTraversal(TreeNode* root) {
        std::vector<int> result;
        std::stack<TreeNode*> waiting;
        TreeNode* current = root;
        while (current != nullptr || !waiting.empty()) {
            while (current != nullptr) {
                waiting.push(current);
                current = current->left;
            }
            current = waiting.top();
            waiting.pop();
            result.push_back(current->val);
            current = current->right;
        }
        return result;
    }
};
