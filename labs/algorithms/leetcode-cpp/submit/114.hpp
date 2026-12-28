class Solution {
public:
    void flatten(TreeNode* root) {
        TreeNode* current = root;
        while (current != nullptr) {
            if (current->left != nullptr) {
                TreeNode* last = current->left;
                while (last->right != nullptr)
                    last = last->right;
                last->right = current->right;
                current->right = current->left;
                current->left = nullptr;
            }
            current = current->right;
        }
    }
};
