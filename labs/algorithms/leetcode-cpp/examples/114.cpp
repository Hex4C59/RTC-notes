#include "../common/tree.hpp"
#include "../submit/114.hpp"
#include <iostream>

int main() {

    TreeNode leaf(6), other(9);
    TreeNode left(2, &leaf, nullptr);
    TreeNode root(8, &left, &other);
    Solution().flatten(&root);
    for (auto* node = &root; node; node = node->right)
        std::cout << node->val << '\n';
}
