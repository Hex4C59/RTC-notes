#include "../common/list.hpp"
#include "../submit/143.hpp"
#include <iostream>

int main() {

    ListNode e(5), d(4, &e), c(3, &d), b(2, &c), a(1, &b);
    Solution().reorderList(&a);
    for (ListNode* node = &a; node != nullptr; node = node->next)
        std::cout << node->val << '\n';
}
