#include "../common/list.hpp"
#include "../submit/LCR141.hpp"
#include <iostream>

int main() {
    ListNode c(7, nullptr);
    ListNode b(4, &c);
    ListNode a(2, &b);
    auto* head = Solution().trainningPlan(&a);
    for (auto* node = head; node != nullptr; node = node->next)
        std::cout << node->val << '\n';
}
