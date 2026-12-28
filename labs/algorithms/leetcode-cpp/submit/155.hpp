#include <algorithm>
#include <stack>

class MinStack {
    struct Entry {
        int value;
        int minimum;
    };
    std::stack<Entry> items;

public:
    MinStack() = default;

    void push(int value) {
        int minimum = items.empty() ? value : std::min(value, items.top().minimum);
        items.push({value, minimum});
    }
    void pop() { items.pop(); }
    int top() { return items.top().value; }
    int getMin() { return items.top().minimum; }
};
