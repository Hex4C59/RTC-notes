class Solution {
public:
    bool isPalindrome(ListNode* head) {
        auto reverse = [](ListNode* first) {
            ListNode* previous = nullptr;
            while (first != nullptr) {
                ListNode* next = first->next;
                first->next = previous;
                previous = first;
                first = next;
            }
            return previous;
        };
        ListNode* middle = head;
        ListNode* fast = head;
        while (fast->next != nullptr && fast->next->next != nullptr) {
            middle = middle->next;
            fast = fast->next->next;
        }
        ListNode* second = reverse(middle->next);
        ListNode* left = head;
        ListNode* right = second;
        bool same = true;
        while (right != nullptr) {
            if (left->val != right->val) {
                same = false;
                break;
            }
            left = left->next;
            right = right->next;
        }
        middle->next = reverse(second);
        return same;
    }
};
