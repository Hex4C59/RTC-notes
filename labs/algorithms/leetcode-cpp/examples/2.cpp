#include "../common/list.hpp"
#include "../submit/2.hpp"
#include <iostream>

int main() {

    ListNode high(9), low(9, &high), single(1);
    ListNode* result = Solution().addTwoNumbers(&low, &single);
    while (result != nullptr) {
        std::cout << result->val << '\n';
        ListNode* next = result->next;
        delete result;
        result = next;
    }
}
