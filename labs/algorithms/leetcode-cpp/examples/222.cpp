#include "../common/tree.hpp"
#include "../submit/222.hpp"
#include <iostream>

int main() {

    TreeNode a(4), b(5), c(6);
    TreeNode left(2, &a, &b), right(3, &c, nullptr);
    TreeNode root(1, &left, &right);
    std::cout << Solution().countNodes(&root) << '\n';
}
