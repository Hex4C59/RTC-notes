#include "../common/list.hpp"
#include "../submit/LCR140.hpp"
#include <iostream>

int main() {

    ListNode d(2), c(7, &d), b(5, &c), a(3, &b);
    auto* result = Solution().trainingPlan(&a, 2);
    if (result) std::cout << result->val << '\n';
}
