#include "../common/tree.hpp"
#include "../submit/LCR175.hpp"
#include <iostream>

int main() {

    TreeNode d(8), b(4, nullptr, &d), c(7), a(1, &b, &c);
    std::cout << Solution().calculateDepth(&a) << '\n';
}
