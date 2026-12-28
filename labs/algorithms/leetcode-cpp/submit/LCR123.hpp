#include <vector>

class Solution {
public:
    std::vector<int> reverseBookList(ListNode* head) {
        std::vector<int> books;
        for (ListNode* node = head; node != nullptr; node = node->next) {
            books.push_back(node->val);
        }
        int left = 0;
        int right = static_cast<int>(books.size()) - 1;
        while (left < right) {
            int saved = books[left];
            books[left] = books[right];
            books[right] = saved;
            ++left;
            --right;
        }
        return books;
    }
};
