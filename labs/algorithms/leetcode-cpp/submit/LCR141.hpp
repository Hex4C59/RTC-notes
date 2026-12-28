class Solution {
public:
    ListNode* trainningPlan(ListNode* head) {
        if (head == nullptr) return nullptr;
        ListNode* tail = head;
        while (tail->next != nullptr) {
            ListNode* moved = tail->next;
            tail->next = moved->next;
            moved->next = head;
            head = moved;
        }
        return head;
    }
};
