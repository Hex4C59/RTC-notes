#include <stack>

class Solution {
public:
    int findTargetNode(TreeNode* root, int cnt) {
        std::stack<TreeNode*> path;
        TreeNode* current = root;
        while (current || !path.empty()) {
            while (current) {
                path.push(current);
                current = current->right;
            }
            current = path.top();
            path.pop();
            --cnt;
            if (cnt == 0) return current->val;
            current = current->left;
        }
        return 0;
    }
};
