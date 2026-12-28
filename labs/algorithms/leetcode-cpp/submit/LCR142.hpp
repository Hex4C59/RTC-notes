class Solution {
public:
    ListNode* trainningPlan(ListNode* l1, ListNode* l2) {
        ListNode dummy;
        ListNode* tail = &dummy;
        while (l1 != nullptr && l2 != nullptr) {
            ListNode* chosen = nullptr;
            if (l1->val <= l2->val) {
                chosen = l1;
                l1 = l1->next;
            } else {
                chosen = l2;
                l2 = l2->next;
            }
            chosen->next = nullptr;
            tail->next = chosen;
            tail = chosen;
        }
        tail->next = (l1 != nullptr) ? l1 : l2;
        return dummy.next;
    }
};
