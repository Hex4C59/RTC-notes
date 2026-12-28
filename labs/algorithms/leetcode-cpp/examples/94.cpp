#include "../common/tree.hpp"
#include "../submit/94.hpp"
#include <iostream>

int main() {

    TreeNode leaf(3);
    TreeNode left(1, nullptr, &leaf);
    TreeNode root(2, &left, nullptr);
    for (int value : Solution().inorderTraversal(&root))
        std::cout << value << '\n';
}
