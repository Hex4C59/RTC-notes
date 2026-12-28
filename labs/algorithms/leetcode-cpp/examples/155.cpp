#include "../submit/155.hpp"
#include <iostream>

int main() {

    MinStack numbers;
    numbers.push(5);
    numbers.push(2);
    numbers.push(2);
    std::cout << numbers.getMin() << '\n';
    numbers.pop();
    std::cout << numbers.getMin() << '\n';
    numbers.pop();
    std::cout << numbers.top() << '\n';
}
