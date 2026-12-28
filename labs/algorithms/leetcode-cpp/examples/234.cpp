#include "../common/list.hpp"
#include "../submit/234.hpp"
#include <iostream>

int main() {

    ListNode d(1), c(2, &d), b(2, &c), a(1, &b);
    std::cout << std::boolalpha << Solution().isPalindrome(&a) << '\n';
    std::cout << (a.next == &b && b.next == &c && c.next == &d && d.next == nullptr)
              << '\n';
}
