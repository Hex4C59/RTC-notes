#include "../common/list.hpp"
#include "../submit/141.hpp"
#include <iostream>

int main() {

    ListNode a(3), b(8), c(5), d(9);
    a.next = &b;
    b.next = &c;
    c.next = &d;
    d.next = &b;
    std::cout << std::boolalpha << Solution().hasCycle(&a) << '\n';
}
