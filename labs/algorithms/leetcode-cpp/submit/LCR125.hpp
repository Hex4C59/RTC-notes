#include <stack>

class CQueue {
    std::stack<int> returned;
    std::stack<int> ready;

public:
    CQueue() = default;
    void appendTail(int value) { returned.push(value); }
    int deleteHead() {
        if (ready.empty()) {
            while (!returned.empty()) {
                ready.push(returned.top());
                returned.pop();
            }
        }
        if (ready.empty()) return -1;
        int book = ready.top();
        ready.pop();
        return book;
    }
};
