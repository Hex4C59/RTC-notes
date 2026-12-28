#include "../common/tree.hpp"
#include "../submit/LCR145.hpp"
#include <iostream>

int main() {

    TreeNode a(6), b(6), left(2, &a, nullptr), right(2, nullptr, &b);
    TreeNode root(9, &left, &right);
    std::cout << std::boolalpha << Solution().checkSymmetricTree(&root) << '\n';
}
