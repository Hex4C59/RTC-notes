#include <vector>

class Solution {
public:
    bool validateBookSequences(std::vector<int>& putIn, std::vector<int>& takeOut) {
        std::vector<int> shelf;
        int next = 0;
        for (int book : putIn) {
            shelf.push_back(book);
            while (!shelf.empty() && shelf.back() == takeOut[next]) {
                shelf.pop_back();
                ++next;
            }
        }
        return shelf.empty();
    }
};
