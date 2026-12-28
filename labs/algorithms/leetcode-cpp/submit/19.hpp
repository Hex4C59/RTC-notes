class Solution {
public:
    ListNode* removeNthFromEnd(ListNode* head, int n) {
        ListNode dummy(0, head);
        ListNode* front = &dummy;
        ListNode* before = &dummy;
        for (int step = 0; step < n; ++step) {
            front = front->next;
        }
        while (front->next != nullptr) {
            front = front->next;
            before = before->next;
        }
        before->next = before->next->next;
        return dummy.next;
    }
};
