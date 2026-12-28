#include "../common/tree.hpp"
#include "../submit/LCR143.hpp"
#include <iostream>

int main() {

    TreeNode first(5), child(2), extra(8), second(5, &child, &extra),
        root(9, &first, &second);
    TreeNode required(2), pattern(5, &required, nullptr);
    std::cout << std::boolalpha << Solution().isSubStructure(&root, &pattern) << '\n';
}
