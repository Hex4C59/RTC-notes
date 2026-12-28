#include "../common/tree.hpp"
#include "../submit/LCR144.hpp"
#include <iostream>

int main() {

    TreeNode bottom(1), left(3, &bottom, nullptr), right(9), root(7, &left, &right);
    TreeNode* result = Solution().flipTree(&root);
    std::cout << result->left->val << '\n' << result->right->val << '\n';
    std::cout << result->right->right->val << '\n';
}
