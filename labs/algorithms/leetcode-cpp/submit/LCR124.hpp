#include <stack>
#include <vector>

class Solution {
public:
    TreeNode* deduceTree(std::vector<int>& preorder, std::vector<int>& inorder) {
        if (preorder.empty()) return nullptr;
        TreeNode* root = new TreeNode(preorder.front());
        std::stack<TreeNode*> open;
        open.push(root);
        int nextInorder = 0;
        for (int index = 1; index < static_cast<int>(preorder.size()); ++index) {
            TreeNode* node = new TreeNode(preorder[index]);
            TreeNode* parent = open.top();
            if (parent->val != inorder[nextInorder]) {
                parent->left = node;
            } else {
                while (!open.empty() && open.top()->val == inorder[nextInorder]) {
                    parent = open.top();
                    open.pop();
                    ++nextInorder;
                }
                parent->right = node;
            }
            open.push(node);
        }
        return root;
    }
};
