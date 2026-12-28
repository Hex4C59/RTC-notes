#include "../common/tree.hpp"
#include "../submit/LCR151.hpp"
#include <iostream>

int main() {

    TreeNode lamp2(2), lamp6(6), lamp4(4);
    TreeNode left(3, &lamp2, &lamp6);
    TreeNode right(7, nullptr, &lamp4);
    TreeNode root(9, &left, &right);

    for (const auto& row : Solution().decorateRecord(&root)) {
        for (int color : row)
            std::cout << '[' << color << ']';
        std::cout << '\n';
    }
}
