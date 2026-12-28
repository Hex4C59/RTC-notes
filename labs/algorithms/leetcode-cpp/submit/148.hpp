class Solution {
public:
    ListNode* sortList(ListNode* head) {
        int length = 0;
        for (ListNode* node = head; node != nullptr; node = node->next)
            ++length;
        auto cut = [](ListNode* first, int width) -> ListNode* {
            if (first == nullptr) return nullptr;
            for (int step = 1; step < width && first->next != nullptr; ++step) {
                first = first->next;
            }
            ListNode* rest = first->next;
            first->next = nullptr;
            return rest;
        };
        ListNode dummy(0, head);
        for (int width = 1; width < length; width *= 2) {
            ListNode* rest = dummy.next;
            ListNode* tail = &dummy;
            while (rest != nullptr) {
                ListNode* left = rest;
                ListNode* right = cut(left, width);
                rest = cut(right, width);
                while (left != nullptr || right != nullptr) {
                    if (right == nullptr || (left != nullptr && left->val <= right->val)) {
                        tail->next = left;
                        left = left->next;
                    } else {
                        tail->next = right;
                        right = right->next;
                    }
                    tail = tail->next;
                }
            }
        }
        return dummy.next;
    }
};
