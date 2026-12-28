#include "../common/tree.hpp"
#include "../submit/226.hpp"
#include <iostream>

int main() {

    TreeNode leaf(1);
    TreeNode child(3, &leaf, nullptr);
    TreeNode root(7, &child, nullptr);
    auto* result = Solution().invertTree(&root);
    std::cout << result->val << ' ' << result->right->val << ' '
              << result->right->right->val << '\n';
}
