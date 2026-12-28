#include "../common/tree.hpp"
#include "../submit/101.hpp"
#include <iostream>

int main() {

    TreeNode a(4), b(4);
    TreeNode left(2, nullptr, &a), right(2, &b, nullptr);
    TreeNode root(8, &left, &right);
    std::cout << std::boolalpha << Solution().isSymmetric(&root) << '\n';
}
