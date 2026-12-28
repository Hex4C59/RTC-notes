#include "../common/random_list.hpp"
#include "../submit/LCR154.hpp"
#include <iostream>

int main() {

    Node a(6), b(6), c(4);
    a.next = &b;
    b.next = &c;
    a.random = &c;
    b.random = &a;
    c.random = &c;
    Node* copy = Solution().copyRandomList(&a);
    for (Node* node = copy; node != nullptr; node = node->next) {
        std::cout << node->val << " -> ";
        if (node->random)
            std::cout << node->random->val;
        else
            std::cout << "null";
        std::cout << '\n';
    }
    while (copy) {
        Node* next = copy->next;
        delete copy;
        copy = next;
    }
}
