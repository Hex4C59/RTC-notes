#include "../common/tree.hpp"
#include "../submit/105.hpp"
#include <iostream>

int main() {
    std::vector<int> preorder{4, 2, 7, 6};
    std::vector<int> inorder{2, 4, 6, 7};
    TreeNode* root = Solution().buildTree(preorder, inorder);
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
