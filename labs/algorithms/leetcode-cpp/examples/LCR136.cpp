#include "../common/list.hpp"
#include "../submit/LCR136.hpp"
#include <iostream>

int main() {
    ListNode c(6, nullptr);
    ListNode b(8, &c);
    ListNode a(4, &b);
    auto* head = Solution().deleteNode(&a, 8);
    for (auto* node = head; node != nullptr; node = node->next)
        std::cout << node->val << '\n';
}
