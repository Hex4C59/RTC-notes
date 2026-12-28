class Solution {
public:
    ListNode* deleteNode(ListNode* head, int val) {
        ListNode dummy(0, head);
        ListNode* before = &dummy;
        while (before->next != nullptr && before->next->val != val) {
            before = before->next;
        }
        if (before->next != nullptr) {
            ListNode* removed = before->next;
            before->next = removed->next;
        }
        return dummy.next;
    }
};
