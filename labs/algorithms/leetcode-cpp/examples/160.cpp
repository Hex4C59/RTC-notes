#include "../common/list.hpp"
#include "../submit/160.hpp"
#include <iostream>

int main() {

    ListNode last(9), shared(7, &last);
    ListNode a2(2, &shared), a1(1, &a2);
    ListNode b1(2, &shared);
    auto* found = Solution().getIntersectionNode(&a1, &b1);
    std::cout << std::boolalpha << (found == &shared) << '\n';
}
