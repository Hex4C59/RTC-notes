#include "../common/tree.hpp"
#include "../submit/129.hpp"
#include <iostream>

int main() {

    TreeNode left(0), right(5);
    TreeNode root(2, &left, &right);
    std::cout << Solution().sumNumbers(&root) << '\n';
}
