#include "../common/list.hpp"
#include "../submit/148.hpp"
#include <iostream>

int main() {
    ListNode e(0, nullptr);
    ListNode d(2, &e);
    ListNode c(3, &d);
    ListNode b(1, &c);
    ListNode a(4, &b);
    auto* head = Solution().sortList(&a);
    for (auto* node = head; node != nullptr; node = node->next)
        std::cout << node->val << '\n';
}
