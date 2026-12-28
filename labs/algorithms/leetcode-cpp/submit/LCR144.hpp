#include <stack>
#include <utility>

class Solution {
public:
    TreeNode* flipTree(TreeNode* root) {
        if (root == nullptr) return nullptr;
        std::stack<TreeNode*> todo;
        todo.push(root);
        while (!todo.empty()) {
            TreeNode* current = todo.top();
            todo.pop();
            std::swap(current->left, current->right);
            if (current->right) todo.push(current->right);
            if (current->left) todo.push(current->left);
        }
        return root;
    }
};
