#include "../common/tree.hpp"
#include "../submit/106.hpp"
#include <iostream>

int main() {
    std::vector<int> postorder{2, 6, 7, 4};
    std::vector<int> inorder{2, 4, 6, 7};
    TreeNode* root = Solution().buildTree(inorder, postorder);
    std::vector<TreeNode*> todo{root};
    while (!todo.empty()) {
        TreeNode* node = todo.back();
        todo.pop_back();
        std::cout << node->val << '\n';
        if (node->right) todo.push_back(node->right);
        if (node->left) todo.push_back(node->left);
        delete node;
    }
}
