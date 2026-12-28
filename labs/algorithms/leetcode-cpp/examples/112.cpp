#include "../common/tree.hpp"
#include "../submit/112.hpp"
#include <iostream>

int main() {

    TreeNode left(4), right(-2);
    TreeNode root(5, &left, &right);
    std::cout << std::boolalpha << Solution().hasPathSum(&root, 3) << '\n';
}
