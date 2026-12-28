#include <stack>

class MinStack {
    std::stack<int> values;
    std::stack<int> minima;

public:
    MinStack() = default;
    void push(int x) {
        values.push(x);
        if (minima.empty() || x <= minima.top()) minima.push(x);
    }
    void pop() {
        if (values.top() == minima.top()) minima.pop();
        values.pop();
    }
    int top() { return values.top(); }
    int getMin() { return minima.top(); }
};
