#include "../common/tree.hpp"
#include "../submit/543.hpp"
#include <iostream>

int main() {

    TreeNode first(3), second(7);
    TreeNode child(5, &first, &second);
    TreeNode root(1, &child, nullptr);
    std::cout << Solution().diameterOfBinaryTree(&root) << '\n';
}
