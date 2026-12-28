#include "../common/tree.hpp"
#include "../submit/102.hpp"
#include <iostream>

int main() {

    TreeNode leaf(8);
    TreeNode child(4, &leaf, nullptr);
    TreeNode other(9);
    TreeNode root(6, &child, &other);
    for (const auto& row : Solution().levelOrder(&root)) {
        for (std::size_t i = 0; i < row.size(); ++i) {
            if (i) std::cout << ' ';
            std::cout << row[i];
        }
        std::cout << '\n';
    }
}
