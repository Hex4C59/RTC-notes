class Solution {
public:
    ListNode* deleteDuplicates(ListNode* head) {
        ListNode dummy(0, head);
        ListNode* before = &dummy;
        while (before->next != nullptr) {
            ListNode* first = before->next;
            ListNode* after = first->next;
            while (after != nullptr && after->val == first->val) {
                after = after->next;
            }
            if (first->next == after) {
                before = first;
            } else {
                before->next = after;
            }
        }
        return dummy.next;
    }
};
