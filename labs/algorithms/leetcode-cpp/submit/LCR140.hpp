class Solution {
public:
    ListNode* trainingPlan(ListNode* head, int cnt) {
        ListNode* ahead = head;
        ListNode* behind = head;
        for (int step = 0; step < cnt; ++step) {
            ahead = ahead->next;
        }
        while (ahead != nullptr) {
            ahead = ahead->next;
            behind = behind->next;
        }
        return behind;
    }
};
