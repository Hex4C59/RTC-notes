#include "../common/tree.hpp"
#include "../submit/100.hpp"
#include <iostream>

int main() {

    TreeNode a(5), b(5);
    TreeNode first(2, &a, nullptr), second(2, nullptr, &b);
    std::cout << std::boolalpha << Solution().isSameTree(&first, &second) << '\n';
}
