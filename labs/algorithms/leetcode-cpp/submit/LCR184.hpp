#include <deque>
#include <queue>

class Checkout {
    std::queue<int> items;
    std::deque<int> candidates;

public:
    Checkout() = default;
    int get_max() {
        if (candidates.empty()) return -1;
        return candidates.front();
    }
    void add(int value) {
        items.push(value);
        while (!candidates.empty() && candidates.back() < value) {
            candidates.pop_back();
        }
        candidates.push_back(value);
    }
    int remove() {
        if (items.empty()) return -1;
        int first = items.front();
        items.pop();
        if (candidates.front() == first) candidates.pop_front();
        return first;
    }
};
