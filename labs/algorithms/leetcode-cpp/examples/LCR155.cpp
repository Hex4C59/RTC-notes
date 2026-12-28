#include "../common/double_node.hpp"
#include "../submit/LCR155.hpp"
#include <iostream>

int main() {

    Node low(2), middle(4), left(3, &low, &middle), right(8), root(5, &left, &right);
    Node* first = Solution().treeToDoublyList(&root);
    if (first) {
        Node* current = first;
        do {
            std::cout << current->val << '\n';
            current = current->right;
        } while (current != first);
    }
}
