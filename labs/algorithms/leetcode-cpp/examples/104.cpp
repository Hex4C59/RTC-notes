#include "../common/tree.hpp"
#include "../submit/104.hpp"
#include <iostream>

int main() {

    TreeNode leaf(8);
    TreeNode child(4, &leaf, nullptr);
    TreeNode other(9);
    TreeNode root(6, &child, &other);
    std::cout << Solution().maxDepth(&root) << '\n';
}
