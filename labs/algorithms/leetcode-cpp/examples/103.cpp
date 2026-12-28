#include "../common/tree.hpp"
#include "../submit/103.hpp"
#include <iostream>

int main() {
    TreeNode leaf(6);
    TreeNode left(2, nullptr, &leaf), right(5);
    TreeNode root(8, &left, &right);
    for (const auto& row : Solution().zigzagLevelOrder(&root)) {
        for (std::size_t i = 0; i < row.size(); ++i) {
            if (i) std::cout << ' ';
            std::cout << row[i];
        }
        std::cout << '\n';
    }
}
