#include "../common/tree.hpp"
#include "../submit/LCR124.hpp"
#include <iostream>
#include <queue>

int main() {

    std::vector<int> preorder{4, 2, 7, 6};
    std::vector<int> inorder{2, 4, 6, 7};
    TreeNode* root = Solution().deduceTree(preorder, inorder);
    std::queue<TreeNode*> waiting;
    if (root) waiting.push(root);
    while (!waiting.empty()) {
        TreeNode* node = waiting.front();
        waiting.pop();
        std::cout << node->val << '\n';
        if (node->left) waiting.push(node->left);
        if (node->right) waiting.push(node->right);
        delete node;
    }
}
