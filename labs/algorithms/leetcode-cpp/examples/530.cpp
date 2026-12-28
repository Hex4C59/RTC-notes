#include "../common/tree.hpp"
#include "../submit/530.hpp"
#include <iostream>

int main() {

    TreeNode inside(5);
    TreeNode left(2, nullptr, &inside), right(9);
    TreeNode root(6, &left, &right);
    std::cout << Solution().getMinimumDifference(&root) << '\n';
}
