#include "../common/tree.hpp"
#include "../submit/124.hpp"
#include <iostream>

int main() {

    TreeNode a(4), b(6), other(-3);
    TreeNode child(5, &a, &b);
    TreeNode root(-8, &child, &other);
    std::cout << Solution().maxPathSum(&root) << '\n';
}
