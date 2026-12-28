#include "../common/list.hpp"
#include "../submit/19.hpp"
#include <iostream>

int main() {
    ListNode d(9, nullptr);
    ListNode c(8, &d);
    ListNode b(6, &c);
    ListNode a(4, &b);
    auto* head = Solution().removeNthFromEnd(&a, 2);
    for (auto* node = head; node != nullptr; node = node->next)
        std::cout << node->val << '\n';
}
