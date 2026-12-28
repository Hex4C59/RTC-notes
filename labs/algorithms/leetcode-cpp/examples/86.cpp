#include "../common/list.hpp"
#include "../submit/86.hpp"
#include <iostream>

int main() {
    ListNode f(2, nullptr);
    ListNode e(5, &f);
    ListNode d(2, &e);
    ListNode c(3, &d);
    ListNode b(1, &c);
    ListNode a(4, &b);
    auto* head = Solution().partition(&a, 3);
    for (auto* node = head; node != nullptr; node = node->next)
        std::cout << node->val << '\n';
}
