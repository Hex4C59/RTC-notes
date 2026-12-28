#include "../common/tree.hpp"
#include "../submit/108.hpp"
#include <iostream>

int main() {

    std::vector<int> values{-2, 1, 4, 8};
    TreeNode* root = Solution().sortedArrayToBST(values);
    std::vector<TreeNode*> pending{root};
    while (!pending.empty()) {
        auto* node = pending.back();
        pending.pop_back();
        std::cout << node->val << '\n';
        if (node->right) pending.push_back(node->right);
        if (node->left) pending.push_back(node->left);
        delete node;
    }
}
