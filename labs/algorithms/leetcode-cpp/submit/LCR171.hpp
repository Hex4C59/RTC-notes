#include <cstddef>

class Solution {
public:
    ListNode* getIntersectionNode(ListNode* headA, ListNode* headB) {
        auto length = [](ListNode* node) {
            std::size_t count = 0;
            while (node != nullptr) {
                ++count;
                node = node->next;
            }
            return count;
        };
        std::size_t sizeA = length(headA);
        std::size_t sizeB = length(headB);
        while (sizeA > sizeB) {
            headA = headA->next;
            --sizeA;
        }
        while (sizeB > sizeA) {
            headB = headB->next;
            --sizeB;
        }
        while (headA != headB) {
            headA = headA->next;
            headB = headB->next;
        }
        return headA;
    }
};
