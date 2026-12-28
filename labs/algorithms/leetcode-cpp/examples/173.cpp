#include "../common/tree.hpp"
#include "../submit/173.hpp"
#include <iostream>

int main() {

    TreeNode inside(5);
    TreeNode left(2, nullptr, &inside), right(9);
    TreeNode root(6, &left, &right);

    BSTIterator it(&root);
    std::cout << std::boolalpha;
    while (it.hasNext())
        std::cout << it.next() << '\n';
    std::cout << it.hasNext() << '\n';
}
