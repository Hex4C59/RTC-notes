#include "../common/list.hpp"
#include "../submit/23.hpp"
#include <iostream>

int main() {

    ListNode a2(4), a1(1, &a2);
    ListNode b2(5), b1(2, &b2);
    ListNode c1(3);
    std::vector<ListNode*> inputs{&a1, &b1, &c1};
    auto* merged = Solution().mergeKLists(inputs);
    for (auto* node = merged; node != nullptr; node = node->next)
        std::cout << node->val << '\n';
}
