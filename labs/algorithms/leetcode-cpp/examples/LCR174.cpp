#include "../common/tree.hpp"
#include "../submit/LCR174.hpp"
#include <iostream>

int main() {

    TreeNode a(3), b(6), c(10, &b, nullptr), root(5, &a, &c);
    std::cout << Solution().findTargetNode(&root, 3) << '\n';
}
