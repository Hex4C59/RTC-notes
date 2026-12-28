class Solution {
public:
    ListNode* partition(ListNode* head, int x) {
        ListNode smallDummy(0), largeDummy(0);
        ListNode* small = &smallDummy;
        ListNode* large = &largeDummy;
        while (head != nullptr) {
            ListNode* next = head->next;
            head->next = nullptr;
            if (head->val < x) {
                small->next = head;
                small = head;
            } else {
                large->next = head;
                large = head;
            }
            head = next;
        }
        small->next = largeDummy.next;
        return smallDummy.next;
    }
};
