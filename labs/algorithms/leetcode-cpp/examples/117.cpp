#include "../common/level_node.hpp"
#include "../submit/117.hpp"
#include <iostream>

int main() {

    Node a(4), b(7);
    Node left(2, nullptr, &a), right(3, &b, nullptr);
    Node root(1, &left, &right);
    auto* top = Solution().connect(&root);
    std::cout << top->left->next->val << ' ' << a.next->val << '\n';
}
