#include "../common/tree.hpp"
#include "../submit/199.hpp"
#include <iostream>

int main() {
    TreeNode leaf(6);
    TreeNode left(2, nullptr, &leaf), right(5);
    TreeNode root(8, &left, &right);
    for (int value : Solution().rightSideView(&root))
        std::cout << value << '\n';
}
