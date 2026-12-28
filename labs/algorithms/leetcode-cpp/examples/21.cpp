#include "../common/list.hpp"
#include "../submit/21.hpp"
#include <iostream>

int main() {

    ListNode lastA(4);
    ListNode firstA(1, &lastA);
    ListNode lastB(3);
    ListNode firstB(1, &lastB);
    auto* head = Solution().mergeTwoLists(&firstA, &firstB);
    while (head != nullptr) {
        std::cout << head->val << '\n';
        head = head->next;
    }
}
