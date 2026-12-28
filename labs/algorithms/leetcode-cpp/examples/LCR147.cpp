#include "../submit/LCR147.hpp"
#include <iostream>

int main() {

    MinStack stack;
    stack.push(5);
    stack.push(2);
    stack.push(2);
    stack.push(7);
    std::cout << stack.getMin() << '\n';
    stack.pop();
    stack.pop();
    std::cout << stack.getMin() << '\n';
    stack.pop();
    std::cout << stack.top() << '\n';
}
