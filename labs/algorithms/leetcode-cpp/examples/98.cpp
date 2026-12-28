#include "../common/tree.hpp"
#include "../submit/98.hpp"
#include <iostream>

int main() {

    TreeNode hidden(4);
    TreeNode right(8, &hidden, nullptr);
    TreeNode root(5, nullptr, &right);
    std::cout << std::boolalpha << Solution().isValidBST(&root) << '\n';
}
