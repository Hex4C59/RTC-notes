#include "../common/tree.hpp"
#include "../submit/LCR176.hpp"
#include <iostream>

int main() {

    TreeNode c(4), b(2, &c, nullptr), a(7, &b, nullptr);
    std::cout << std::boolalpha << Solution().isBalanced(&a) << '\n';
}
