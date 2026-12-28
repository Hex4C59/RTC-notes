class Solution {
public:
    ListNode* reverseKGroup(ListNode* head, int k) {
        ListNode dummy(0, head);
        ListNode* before = &dummy;
        while (true) {
            ListNode* last = before;
            for (int step = 0; step < k && last != nullptr; ++step) {
                last = last->next;
            }
            if (last == nullptr) break;
            ListNode* after = last->next;
            ListNode* first = before->next;
            ListNode* current = first;
            ListNode* previous = after;
            while (current != after) {
                ListNode* next = current->next;
                current->next = previous;
                previous = current;
                current = next;
            }
            before->next = previous;
            before = first;
        }
        return dummy.next;
    }
};
