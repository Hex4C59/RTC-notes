#include "../common/tree.hpp"
#include "../submit/LCR153.hpp"
#include <iostream>

int main() {

    TreeNode a(-1), b(2), left(2, &a, &b), right(1), root(4, &left, &right);
    for (const auto& path : Solution().pathTarget(&root, 5)) {
        for (int value : path)
            std::cout << '[' << value << ']';
        std::cout << '\n';
    }
}
