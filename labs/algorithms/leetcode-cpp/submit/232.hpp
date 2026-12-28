#include <stack>

class MyQueue {
    std::stack<int> incoming;
    std::stack<int> outgoing;
    void prepareFront() {
        if (!outgoing.empty()) return;
        while (!incoming.empty()) {
            outgoing.push(incoming.top());
            incoming.pop();
        }
    }

public:
    MyQueue() = default;
    void push(int x) { incoming.push(x); }
    int pop() {
        prepareFront();
        int front = outgoing.top();
        outgoing.pop();
        return front;
    }
    int peek() {
        prepareFront();
        return outgoing.top();
    }
    bool empty() { return incoming.empty() && outgoing.empty(); }
};
