#include "../common/tree.hpp"
#include "../submit/637.hpp"
#include <iostream>

int main() {
    TreeNode leaf(6);
    TreeNode left(2, nullptr, &leaf), right(5);
    TreeNode root(8, &left, &right);
    for (double mean : Solution().averageOfLevels(&root))
        std::cout << mean << '\n';
}
