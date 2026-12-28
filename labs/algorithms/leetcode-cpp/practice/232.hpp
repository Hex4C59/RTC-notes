#include <stack>
#include <stdexcept>

class MyQueue {
public:
    MyQueue() { throw std::logic_error("not implemented"); }

    void push(int x) { throw std::logic_error("not implemented"); }

    int pop() { throw std::logic_error("not implemented"); }

    int peek() { throw std::logic_error("not implemented"); }

    bool empty() { throw std::logic_error("not implemented"); }
};
