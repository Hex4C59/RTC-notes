class Solution {
public:
    int countNodes(TreeNode* root) {
        auto leftHeight = [](TreeNode* node) {
            int height = 0;
            while (node != nullptr) {
                ++height;
                node = node->left;
            }
            return height;
        };
        int result = 0;
        TreeNode* current = root;
        while (current != nullptr) {
            int left = leftHeight(current->left);
            int right = leftHeight(current->right);
            if (left == right) {
                result += 1 << left;
                current = current->right;
            } else {
                result += 1 << right;
                current = current->left;
            }
        }
        return result;
    }
};
