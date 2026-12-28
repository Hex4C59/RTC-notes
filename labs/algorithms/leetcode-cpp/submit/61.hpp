class Solution {
public:
    ListNode* rotateRight(ListNode* head, int k) {
        if (head == nullptr || head->next == nullptr) return head;
        int length = 1;
        ListNode* tail = head;
        while (tail->next != nullptr) {
            tail = tail->next;
            ++length;
        }
        int shift = k % length;
        if (shift == 0) return head;
        ListNode* newTail = head;
        for (int step = 1; step < length - shift; ++step) {
            newTail = newTail->next;
        }
        ListNode* newHead = newTail->next;
        tail->next = head;
        newTail->next = nullptr;
        return newHead;
    }
};
