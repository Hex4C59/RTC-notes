#include "../submit/150.hpp"
#include <iostream>

int main() {

    std::vector<std::string> tokens{"7", "2", "3", "*", "-"};
    std::cout << Solution().evalRPN(tokens) << '\n';
}
