#include "../common/list.hpp"
#include "../submit/206.hpp"
#include <iostream>

int main() {

    ListNode third(7);
    ListNode second(4, &third);
    ListNode first(2, &second);
    ListNode* head = Solution().reverseList(&first);
    while (head != nullptr) {
        std::cout << head->val << '\n';
        head = head->next;
    }
}
