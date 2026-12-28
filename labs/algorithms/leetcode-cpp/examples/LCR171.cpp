#include "../common/list.hpp"
#include "../submit/LCR171.hpp"
#include <iostream>

int main() {

    ListNode a(1), b(2), c(2), d(7), e(9);
    a.next = &b;
    b.next = &d;
    c.next = &d;
    d.next = &e;
    auto* common = Solution().getIntersectionNode(&a, &c);
    if (common) std::cout << common->val << '\n';
}
