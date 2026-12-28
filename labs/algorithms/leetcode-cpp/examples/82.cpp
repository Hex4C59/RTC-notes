#include "../common/list.hpp"
#include "../submit/82.hpp"
#include <iostream>

int main() {
    ListNode f(4, nullptr);
    ListNode e(3, &f);
    ListNode d(3, &e);
    ListNode c(2, &d);
    ListNode b(1, &c);
    ListNode a(1, &b);
    auto* head = Solution().deleteDuplicates(&a);
    for (auto* node = head; node != nullptr; node = node->next)
        std::cout << node->val << '\n';
}
