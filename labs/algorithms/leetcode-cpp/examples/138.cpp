#include "../common/random_list.hpp"
#include "../submit/138.hpp"
#include <iostream>

int main() {

    Node a(7), b(7), c(2);
    a.next = &b;
    b.next = &c;
    a.random = &c;
    b.random = &a;
    c.random = &c;
    Node* copy = Solution().copyRandomList(&a);
    std::cout << std::boolalpha << (copy != &a && copy->random == copy->next->next) << '\n';
    std::cout << (copy->next->random == copy && a.next == &b) << '\n';
    while (copy != nullptr) {
        Node* next = copy->next;
        delete copy;
        copy = next;
    }
}
