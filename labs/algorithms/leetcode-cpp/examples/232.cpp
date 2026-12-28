#include "../submit/232.hpp"
#include <iostream>

int main() {

    MyQueue line;
    line.push(4);
    line.push(7);
    std::cout << line.peek() << '\n';
    line.push(9);
    std::cout << line.pop() << '\n' << line.pop() << '\n' << line.pop() << '\n';
    std::cout << std::boolalpha << line.empty() << '\n';
}
