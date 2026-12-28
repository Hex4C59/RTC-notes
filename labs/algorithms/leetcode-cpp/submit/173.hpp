#include <stack>

class BSTIterator {
    std::stack<TreeNode*> waiting;
    void pushLeft(TreeNode* node) {
        while (node != nullptr) {
            waiting.push(node);
            node = node->left;
        }
    }

public:
    BSTIterator(TreeNode* root) { pushLeft(root); }
    int next() {
        TreeNode* current = waiting.top();
        waiting.pop();
        pushLeft(current->right);
        return current->val;
    }
    bool hasNext() { return !waiting.empty(); }
};
