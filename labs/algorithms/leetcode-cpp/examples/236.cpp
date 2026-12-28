#include "../common/tree.hpp"
#include "../submit/236.hpp"
#include <iostream>

int main() {

    TreeNode a(3), b(6), c(9);
    TreeNode left(5, &a, &b);
    TreeNode root(8, &left, &c);
    std::cout << Solution().lowestCommonAncestor(&root, &a, &b)->val << '\n';
}
