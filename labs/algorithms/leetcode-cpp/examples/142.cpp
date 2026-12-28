#include "../common/list.hpp"
#include "../submit/142.hpp"
#include <iostream>

int main() {

    ListNode a(6), b(4), c(8), d(2);
    a.next = &b;
    b.next = &c;
    c.next = &d;
    d.next = &b;
    auto* found = Solution().detectCycle(&a);
    std::cout << std::boolalpha << (found == &b) << '\n';
    d.next = nullptr;
}
