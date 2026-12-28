#include "../common/list.hpp"
#include "../submit/92.hpp"
#include <iostream>

int main() {
    ListNode e(5, nullptr);
    ListNode d(4, &e);
    ListNode c(3, &d);
    ListNode b(2, &c);
    ListNode a(1, &b);
    auto* head = Solution().reverseBetween(&a, 2, 4);
    for (auto* node = head; node != nullptr; node = node->next)
        std::cout << node->val << '\n';
}
