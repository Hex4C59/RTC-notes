#include "../common/tree.hpp"
#include "../submit/LCR193.hpp"
#include <iostream>

int main() {

    TreeNode a(8), b(5), c(9), d(3), e(6);
    a.left = &b;
    a.right = &c;
    b.left = &d;
    b.right = &e;
    std::cout << Solution().lowestCommonAncestor(&a, &d, &e)->val << '\n';
}
