#include "../common/list.hpp"
#include "../submit/LCR142.hpp"
#include <iostream>

int main() {

    ListNode lastA(5), firstA(2, &lastA);
    ListNode lastB(4), firstB(2, &lastB);
    auto* head = Solution().trainningPlan(&firstA, &firstB);
    for (auto* node = head; node; node = node->next)
        std::cout << node->val << '\n';
}
