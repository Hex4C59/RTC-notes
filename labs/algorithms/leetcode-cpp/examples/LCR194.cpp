#include "../common/tree.hpp"
#include "../submit/LCR194.hpp"
#include <iostream>

int main() {

    TreeNode a(8), b(9), c(5), d(3), e(6);
    a.left = &b;
    a.right = &c;
    b.left = &d;
    b.right = &e;
    std::cout << Solution().lowestCommonAncestor(&a, &d, &e)->val << '\n';
}
