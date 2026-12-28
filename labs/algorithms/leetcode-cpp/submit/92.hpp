class Solution {
public:
    ListNode* reverseBetween(ListNode* head, int left, int right) {
        ListNode dummy(0, head);
        ListNode* before = &dummy;
        for (int pos = 1; pos < left; ++pos) {
            before = before->next;
        }
        ListNode* tail = before->next;
        for (int step = 0; step < right - left; ++step) {
            ListNode* moved = tail->next;
            tail->next = moved->next;
            moved->next = before->next;
            before->next = moved;
        }
        return dummy.next;
    }
};
