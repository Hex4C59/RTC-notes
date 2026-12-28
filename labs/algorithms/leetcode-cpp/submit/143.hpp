class Solution {
public:
    void reorderList(ListNode* head) {
        if (head == nullptr || head->next == nullptr) return;
        ListNode* slow = head;
        ListNode* fast = head;
        while (fast->next != nullptr && fast->next->next != nullptr) {
            slow = slow->next;
            fast = fast->next->next;
        }
        ListNode* current = slow->next;
        slow->next = nullptr;
        ListNode* reversed = nullptr;
        while (current != nullptr) {
            ListNode* after = current->next;
            current->next = reversed;
            reversed = current;
            current = after;
        }
        ListNode* first = head;
        while (reversed != nullptr) {
            ListNode* nextFirst = first->next;
            ListNode* nextSecond = reversed->next;
            first->next = reversed;
            reversed->next = nextFirst;
            first = nextFirst;
            reversed = nextSecond;
        }
    }
};
