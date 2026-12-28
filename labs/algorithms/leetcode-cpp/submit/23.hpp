#include <queue>
#include <vector>

class Solution {
public:
    ListNode* mergeKLists(std::vector<ListNode*>& lists) {
        auto later = [](ListNode* a, ListNode* b) { return a->val > b->val; };
        std::priority_queue<ListNode*, std::vector<ListNode*>, decltype(later)> pending(
            later);
        for (auto* head : lists) {
            if (head != nullptr) pending.push(head);
        }
        ListNode dummy(0);
        ListNode* tail = &dummy;
        while (!pending.empty()) {
            ListNode* first = pending.top();
            pending.pop();
            if (first->next != nullptr) pending.push(first->next);
            first->next = nullptr;
            tail->next = first;
            tail = first;
        }
        return dummy.next;
    }
};
