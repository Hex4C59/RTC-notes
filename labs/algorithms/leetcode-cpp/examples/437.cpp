#include "../common/tree.hpp"
#include "../submit/437.hpp"
#include <iostream>

int main() {

    TreeNode left(0), right(1);
    TreeNode root(1, &left, &right);
    std::cout << Solution().pathSum(&root, 1) << '\n';
}
